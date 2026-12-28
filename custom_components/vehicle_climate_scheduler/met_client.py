"""Opt-in backend forecast transport. No scheduler or vehicle commands."""
import asyncio
from datetime import datetime, timedelta, timezone
from email.utils import parsedate_to_datetime
import json
import logging
from aiohttp import ClientError, ClientTimeout
from .met_forecast import location_key, forecast_temperature
from .ambient_source import AmbientObservation

_LOGGER = logging.getLogger(__name__)
URL = "https://api.met.no/weatherapi/locationforecast/2.0/compact"
MAX_BYTES = 2_000_000
MAX_ENTRIES = 32
MIN_INTERVAL = timedelta(minutes=30)
BACKOFF = timedelta(hours=1)

def http_date(value):
    try:
        date = parsedate_to_datetime(value)
        return date.astimezone(timezone.utc) if date.tzinfo else None
    except (TypeError, ValueError, OverflowError):
        return None

class MetClient:
    """Single shared cache; disk storage contains only rounded locations."""
    def __init__(self, session, store, user_agent):
        self.session = session
        self.store = store
        self.user_agent = user_agent
        self.lock = asyncio.Lock()
        self.entries = {}
        self.blocked_until = None
        self.loaded = False

    async def _load(self):
        if self.loaded:
            return
        data = await self.store.async_load()
        if isinstance(data, dict):
            entries = data.get("entries")
            if isinstance(entries, dict):
                self.entries = {k:v for k,v in list(entries.items())[:MAX_ENTRIES]
                                if isinstance(k,str) and isinstance(v,dict)}
            self.blocked_until = http_date(data.get("blocked_until"))
        self.loaded = True

    async def _save(self):
        from email.utils import format_datetime
        await self.store.async_save({"entries":self.entries,
            "blocked_until":format_datetime(self.blocked_until, usegmt=True) if self.blocked_until else None})

    @staticmethod
    def _key(latitude, longitude):
        lat, lon = location_key(latitude, longitude)
        return f"{lat or 0:.2f},{lon or 0:.2f}"

    def cached(self, latitude, longitude, now):
        key = self._key(latitude, longitude)
        row = self.entries.get(key, {})
        expiry = http_date(row.get("expires"))
        if not expiry or expiry <= now:
            return AmbientObservation(None, "forecast_unavailable")
        return forecast_temperature(row.get("payload"), now)

    async def refresh(self, latitude, longitude, now, permitted=lambda: True):
        """Fetch only on explicit caller request. Return reason, never raw errors."""
        from email.utils import format_datetime
        key = self._key(latitude, longitude)
        lat, lon = key.split(",")
        async with self.lock:
            await self._load()
            if not permitted():
                return AmbientObservation(None, "forecast_not_authorized")
            row = self.entries.get(key, {})
            retry = http_date(row.get("retry_after"))
            expiry = http_date(row.get("expires"))
            if ((retry and retry > now) or (expiry and expiry > now)
                    or (self.blocked_until and self.blocked_until > now)):
                return self.cached(latitude, longitude, now)
            # Never evict an unexpired request restriction to make room for new traffic.
            if key not in self.entries and len(self.entries) >= MAX_ENTRIES:
                for old, data in list(self.entries.items()):
                    dates = [http_date(data.get(k)) for k in ("expires","retry_after")]
                    if all(d is None or d <= now for d in dates):
                        del self.entries[old]
                        break
                else:
                    return AmbientObservation(None, "forecast_cache_full")
            headers = {"User-Agent":self.user_agent,"Accept-Encoding":"gzip, deflate"}
            modified = row.get("last_modified")
            modified_date = http_date(modified)
            if modified_date and modified_date <= now and row.get("payload"):
                headers["If-Modified-Since"] = modified
            # Persist a restriction before I/O so a restart cannot immediately repeat it.
            row = {**row,"retry_after":format_datetime(now+MIN_INTERVAL,usegmt=True)}
            self.entries[key] = row
            await self._save()
            if not permitted():
                return AmbientObservation(None, "forecast_not_authorized")
            try:
                async with self.session.get(URL, params={"lat":lat,"lon":lon},
                        headers=headers, timeout=ClientTimeout(total=8), allow_redirects=False) as response:
                    status = response.status
                    expires = http_date(response.headers.get("Expires"))
                    if status in (429,503):
                        value = response.headers.get("Retry-After","")
                        try:
                            limit = now+timedelta(seconds=max(0,int(value)))
                        except (ValueError,OverflowError):
                            limit = http_date(value)
                        self.blocked_until = max(now+BACKOFF,limit or now,expires or now)
                    elif status in (200,203,304):
                        if status == 203:
                            _LOGGER.warning("MET forecast product is deprecated")
                        if status != 304:
                            body = bytearray()
                            async for chunk in response.content.iter_chunked(65536):
                                body.extend(chunk)
                                if len(body) > MAX_BYTES:
                                    raise ValueError("Forecast response too large")
                            payload = json.loads(body)
                            if not isinstance(payload,dict):
                                raise ValueError("Invalid forecast")
                            row["payload"] = payload
                            row["last_modified"] = response.headers.get("Last-Modified")
                        if row.get("payload"):
                            row["expires"] = format_datetime(expires or now+MIN_INTERVAL,usegmt=True)
                    else:
                        row["retry_after"] = format_datetime(max(now+BACKOFF,expires or now),usegmt=True)
            except (ClientError, asyncio.TimeoutError, ValueError, OverflowError):
                # Do not log URLs, coordinates or exception text.
                row["retry_after"] = format_datetime(now+BACKOFF,usegmt=True)
            await self._save()
            return self.cached(latitude, longitude, now)
