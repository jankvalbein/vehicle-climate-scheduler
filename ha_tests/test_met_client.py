"""Offline tests for shared MET transport; never contact the actual service."""
import asyncio
from copy import deepcopy
from datetime import datetime, timedelta, timezone
from email.utils import format_datetime
import json

import pytest
from custom_components.vehicle_climate_scheduler.met_client import MetClient, URL

NOW = datetime(2026, 12, 10, 12, tzinfo=timezone.utc)
LAT, LON = 58.123456, 5.987654

def date(value):
    return format_datetime(value, usegmt=True)

def payload(now=NOW):
    return {"properties":{"meta":{"updated_at":now.isoformat(),
        "units":{"air_temperature":"celsius"}},
        "timeseries":[{"time":(now+timedelta(hours=i)).isoformat(),
        "data":{"instant":{"details":{"air_temperature":4.5}}}} for i in range(5)]}}

class MemoryStore:
    def __init__(self):
        self.data = None
    async def async_load(self):
        return deepcopy(self.data)
    async def async_save(self, data):
        self.data = deepcopy(data)

class Response:
    def __init__(self, status=200, headers=None, body=None):
        self.status = status
        self.headers = headers or {}
        self.content = self
        self.body = json.dumps(payload()).encode() if body is None else body
    async def __aenter__(self):
        return self
    async def __aexit__(self, *args):
        return False
    async def iter_chunked(self, size):
        for i in range(0,len(self.body),size):
            yield self.body[i:i+size]

class Session:
    def __init__(self,*responses):
        self.responses = list(responses)
        self.calls = []
    def get(self,url,**kwargs):
        self.calls.append((url,kwargs))
        response = self.responses.pop(0)
        if isinstance(response,Exception):
            raise response
        return response

def client(session,store=None):
    return MetClient(session,store or MemoryStore(),"VCS-test/offline")

async def test_rounding_shared_cache_and_restart():
    store = MemoryStore()
    session = Session(Response(headers={"Expires":date(NOW+timedelta(hours=1)),
        "Last-Modified":date(NOW)}))
    met = client(session,store)
    assert (await met.refresh(LAT,LON,NOW)).temperature_celsius == 4.5
    assert (await met.refresh(58.121,5.989,NOW)).valid
    assert len(session.calls) == 1
    url, request = session.calls[0]
    assert url == URL
    assert request["params"] == {"lat":"58.12","lon":"5.99"}
    assert request["headers"]["User-Agent"] == "VCS-test/offline"
    assert request["allow_redirects"] is False
    assert request["timeout"].total == 8
    assert "58.123456" not in json.dumps(store.data)
    after = client(session,store)
    assert (await after.refresh(LAT,LON,NOW+timedelta(minutes=45))).valid
    assert len(session.calls) == 1

async def test_conditional_304():
    later = NOW+timedelta(hours=1)
    session = Session(Response(headers={"Expires":date(later),"Last-Modified":date(NOW)}),
        Response(304,{"Expires":date(later+timedelta(hours=1))}))
    met = client(session)
    await met.refresh(LAT,LON,NOW)
    assert not met.cached(LAT,LON,later).valid
    assert (await met.refresh(LAT,LON,later)).valid
    assert session.calls[1][1]["headers"]["If-Modified-Since"] == date(NOW)
    assert len(session.calls) == 2

async def test_concurrent_profiles_share_request():
    session = Session(Response(headers={"Expires":date(NOW+timedelta(hours=1))}))
    met = client(session)
    results = await asyncio.gather(met.refresh(LAT,LON,NOW),met.refresh(LAT,LON,NOW))
    assert all(x.valid for x in results)
    assert len(session.calls) == 1

@pytest.mark.parametrize("status",[429,503])
async def test_global_backoff_survives_restart(status):
    store = MemoryStore()
    session = Session(Response(status,{"Retry-After":"7200"}))
    met = client(session,store)
    assert not (await met.refresh(LAT,LON,NOW)).valid
    assert not (await met.refresh(60,10,NOW+timedelta(minutes=5))).valid
    after = client(session,store)
    assert not (await after.refresh(60,10,NOW+timedelta(hours=1))).valid
    assert len(session.calls) == 1

@pytest.mark.parametrize("response",[Response(500),Response(302),Response(body=b"invalid"),Response(body=b"[]"),asyncio.TimeoutError()])
async def test_failure_does_not_retry_immediately(response):
    session = Session(response)
    met = client(session)
    assert not (await met.refresh(LAT,LON,NOW)).valid
    assert not (await met.refresh(LAT,LON,NOW+timedelta(minutes=2))).valid
    assert len(session.calls) == 1

async def test_203_and_expired_forecast(caplog):
    session = Session(Response(203,{"Expires":date(NOW+timedelta(hours=1))}))
    met = client(session)
    assert (await met.refresh(LAT,LON,NOW)).valid
    assert "deprecated" in caplog.text
    assert not met.cached(LAT,LON,NOW+timedelta(hours=1)).valid

async def test_empty_304_is_not_valid():
    session = Session(Response(304,{"Expires":date(NOW+timedelta(hours=1))}))
    assert not (await client(session).refresh(LAT,LON,NOW)).valid

async def test_invalid_forecast_never_permits():
    invalid = payload()
    invalid["properties"]["meta"]["updated_at"] = (NOW-timedelta(days=1)).isoformat()
    session = Session(Response(headers={"Expires":date(NOW+timedelta(hours=1))},
        body=json.dumps(invalid).encode()))
    assert not (await client(session).refresh(LAT,LON,NOW)).valid


async def test_shared_client_identifies_current_release(hass):
    from custom_components.vehicle_climate_scheduler.const import VERSION
    from custom_components.vehicle_climate_scheduler.met_runtime import shared_client

    met = shared_client(hass)
    assert met.user_agent.startswith(f"VehicleClimateScheduler/{VERSION} (")
    assert "https://github.com/jankvalbein/vehicle-climate-scheduler" in met.user_agent
    assert shared_client(hass) is met
