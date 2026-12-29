# Vehicle Climate Scheduler (VCS)

Vehicle Climate Scheduler is a custom Home Assistant integration for scheduling electric vehicle cabin preconditioning around planned departures. It uses Home Assistant vehicle integrations; it does not communicate directly with the vehicle manufacturer's API.

**Release status:** Early public distribution. Installation over an existing deployment via Marketplace was operator-confirmed in 0.1.15. The upgrade from 0.1.15 to 0.1.17, retained data, and round-trip activity management were subsequently operator-confirmed on that deployment. Broader compatibility remains unverified. Physical control is a supervised Škoda pilot, not a general vehicle compatibility guarantee.

## Features

- One-off and recurring departures, with independent profiles for multiple vehicles.
- Per-profile departure temperature, duration, timezone and holiday handling.
- Optional round-trip activities with separate outbound and return departures, including a next-day return, in 0.1.17 and later.
- Date-specific cancellation/restoration for an individual leg or both legs, plus series pause and disable controls.
- Upcoming departure overview, activity management and decision history.
- From 0.1.18: permanent activity deletion with confirmation, retaining history; ordinary date-specific cancellations remain reversible.
- From 0.1.18: dashboard follows the Home Assistant user language (English, Norwegian Bokmål, Swedish, Danish, German, French, Spanish and Italian; English fallback). Native calendar generated leg labels use the system language. Translation feedback from fluent speakers is welcome.
- Optional ambient temperature rules using Home Assistant temperature sources or opt-in MET forecasts.
- Native per-profile safety inhibit, simulation and adapter preview.

## Installation (for the approved release only)

Requires Home Assistant 2026.11.0 or later (minimum declared by the package; the tested HA framework is separately recorded in CI) and the built-in Marketplace for managed distribution.

VCS is not yet listed in the default Marketplace catalog. The public GitHub repository can be added as a custom repository.

<!-- ha-marketplace:exclude-start -->
[![Open Vehicle Climate Scheduler in your Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=jankvalbein&repository=vehicle-climate-scheduler&category=integration)

Alternatively, open Settings > Marketplace > Add from link, enter `https://github.com/jankvalbein/vehicle-climate-scheduler`, and select Integration if asked. Connect GitHub when prompted.
<!-- ha-marketplace:exclude-end -->

Install the published release through Marketplace and restart Home Assistant. Subsequent releases can be installed through Marketplace without adding the repository again.

For an existing VCS installation, back up Home Assistant, inhibit physical scheduling for each profile, and independently verify that vehicle climate is off before installing. Do not remove existing VCS configuration entries or storage. Verify that Marketplace uses the same integration domain and directory. After restart refresh the browser and check the version, profiles, activities, calendar, history, safety state and dashboard resource. Do not enable physical operation if anything is missing or mismatched. Restore the backup if migration fails.

## Get started

1. In Settings > Devices & services, add Vehicle Climate Scheduler.
2. Create a vehicle profile or a simulation-only profile. Select the correct supported Home Assistant vehicle device if available.
3. Configure the profile's timezone, country, temperature and duration. Start in Simulation.
4. Add the Vehicle Climate Scheduler dashboard card. Its type is `custom:vehicle-climate-scheduler-card`. Storage-managed dashboard resources are registered by the integration; YAML-mode dashboard resources require manual setup.
5. Create a departure and inspect the upcoming departures and history. Validate simulation before considering physical mode.

### Round-trip planning

Select **Add return** in the activity editor and enter a return departure time. Choose same day or next day explicitly. Both legs share profile, temperature, preconditioning duration, weekly recurrence, and holiday rules. The outbound date defines the shared occurrence, including for overnight returns. The overview and history identify individual departures; either leg or both can be cancelled before their planned climate starts. Existing independently planned trips remain unchanged. A session already started is not stopped by cancellation, and overlapping windows do not preempt a running session.

If rolling back after creating or editing round trips, inhibit physical scheduling and restore the pre-upgrade Home Assistant backup rather than using an older build with newer activity data. Older versions do not understand return-leg fields or leg-specific cancellation state.

Do not use an unsupported vehicle as a physical test. Official Škoda is the only current physical pilot. Other choices exposed by the setup flow must not be interpreted as live-control support. Live mode requires explicit approval and current safety checks. No physical command is guaranteed to be accepted, confirmed or stopped by the vehicle. Verify actual climate state via the vehicle/app when results are uncertain. Do not use VCS safety controls as evidence of vehicle occupancy or safe parking. Do not leave an uncertain session unattended. A pause, cancellation or disable changes scheduling, not an already active session.

## Optional weather and privacy

MET weather is disabled unless explicitly selected and consented to in profile options. For eligible requests the Home Assistant backend sends rounded vehicle position (two decimals) and its public IP is visible to MET. No vehicle identifier is sent to MET. Forecast responses and rounded positions are cached in local Home Assistant storage. Disabling MET prevents future authorized requests for the profile; it does not recall already transmitted data. Outdoor temperature is not cabin temperature. Without usable data, the temperature rule skips preconditioning unless the activity explicitly bypasses that rule; it does not bypass safety.

Weather data: Norwegian Meteorological Institute, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). VCS selects forecast timesteps and rounds coordinates; decisions are VCS-derived, not MET recommendations. Review [MET terms](https://docs.api.met.no/doc/TermsOfService.html). Project contact is the public GitHub issue tracker. Review the MET terms before enabling the optional weather feature.

## Reporting issues

Report reproducible problems with Home Assistant and VCS versions, operating mode, relevant sanitized log excerpts and steps. Do not post vehicle identifiers, addresses, GPS coordinates, authentication credentials or unredacted diagnostic files.

### Request support for another vehicle

We welcome GitHub [issues](https://github.com/jankvalbein/vehicle-climate-scheduler/issues/new) requesting support for other vehicle makes or Home Assistant vehicle integrations that expose cabin climate controls. A request is not a commitment to implement support or a guarantee of compatibility. Currently, only the official Škoda integration is part of the supervised physical pilot.

Please include:

- Vehicle make, model and model year (not VIN or registration number).
- Home Assistant and VCS versions; the vehicle integration's name, domain, version and repository/documentation link.
- Available climate entity types, supported modes, temperature limits, start/stop actions and reported states.
- If known from prior safe use, how the integration reports start, active state and stop, and any confirmation delays or limitations.
- Relevant sanitized logs or documentation, and whether there is a safe simulation/test environment.

Do not post credentials, tokens, VINs, registration numbers, personal addresses, GPS coordinates, or unredacted diagnostics. Do not enable physical control on an unsupported vehicle just to collect this information.

### Contributing translations

The card's source dictionaries are in `frontend_translations/`; Home Assistant's native configuration strings are in `custom_components/vehicle_climate_scheduler/translations/`. The dashboard follows the current user's Home Assistant language, using English for unsupported languages (Norwegian aliases use Bokmål). Date and time presentation continues to use the user's regional settings and vehicle timezone. The new language catalog currently includes English, Norwegian Bokmål, Swedish, Danish, German, French, Spanish and Italian. Translations have automated consistency checks; fluent-speaker reviews and corrections are welcome via GitHub.

For a new locale, copy both English dictionaries, translate the values (not the keys), and retain all named placeholders such as `{date}`. Run `python tools/sync_frontend_locales.py` to regenerate the bundled card, then `python -m unittest discover -s tests -v`. The browser tests cover language switching and fallbacks. The generated card is bundled locally; no runtime translation service is used. Submit translation corrections via GitHub issues or pull requests. User-authored activity names and technical diagnostics are not translated.

## License

VCS software and original project documentation are licensed under the [MIT License](LICENSE), approved by the owner. Third-party material and weather data remain subject to their own terms. The public repository is separate from the private development archive.
