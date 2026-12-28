# Vehicle Climate Scheduler (VCS)

Vehicle Climate Scheduler is a custom Home Assistant integration for scheduling electric vehicle cabin preconditioning around planned departures. It uses Home Assistant vehicle integrations; it does not communicate directly with the vehicle manufacturer's API.

**Release status:** 0.1.15 early public distribution. Installation and update acceptance on an existing Home Assistant deployment are still pending. Physical control is a supervised Škoda pilot, not a general vehicle compatibility guarantee.

## Features

- One-off and recurring departures, with independent profiles for multiple vehicles.
- Per-profile departure temperature, duration, timezone and holiday handling.
- Date-specific cancellation/restoration, series pause and disable controls.
- Upcoming departure overview, activity management and decision history.
- Optional ambient temperature rules using Home Assistant temperature sources or opt-in MET forecasts.
- Native per-profile safety inhibit, simulation and adapter preview.

## Installation (for the approved release only)

Requires Home Assistant 2026.11.0 or later (minimum declared by the package; the tested HA framework is separately recorded in CI) and HACS for managed distribution.

Once [release 0.1.15](https://github.com/jankvalbein/vehicle-climate-scheduler/releases/tag/0.1.15) is available, add `https://github.com/jankvalbein/vehicle-climate-scheduler` under HACS custom repositories, category Integration, download the release, and restart Home Assistant. VCS is not yet listed in the default HACS catalog.

For an existing VCS installation, back up Home Assistant, inhibit physical scheduling for each profile, and independently verify that vehicle climate is off before installing. Do not remove existing VCS configuration entries or storage. Verify that HACS uses the same integration domain and directory. After restart refresh the browser and check the version, profiles, activities, calendar, history, safety state and dashboard resource. Do not enable physical operation if anything is missing or mismatched. Restore the backup if migration fails.

## Get started

1. In Settings > Devices & services, add Vehicle Climate Scheduler.
2. Create a vehicle profile or a simulation-only profile. Select the correct supported Home Assistant vehicle device if available.
3. Configure the profile's timezone, country, temperature and duration. Start in Simulation.
4. Add the Vehicle Climate Scheduler dashboard card. Its type is `custom:vehicle-climate-scheduler-card`. Storage-managed dashboard resources are registered by the integration; YAML-mode dashboard resources require manual setup.
5. Create a departure and inspect the upcoming departures and history. Validate simulation before considering physical mode.

Do not use an unsupported vehicle as a physical test. Official Škoda is the only current physical pilot. Other choices exposed by the setup flow must not be interpreted as live-control support. Live mode requires explicit approval and current safety checks. No physical command is guaranteed to be accepted, confirmed or stopped by the vehicle. Verify actual climate state via the vehicle/app when results are uncertain. Do not use VCS safety controls as evidence of vehicle occupancy or safe parking. Do not leave an uncertain session unattended. A pause, cancellation or disable changes scheduling, not an already active session.

## Optional weather and privacy

MET weather is disabled unless explicitly selected and consented to in profile options. For eligible requests the Home Assistant backend sends rounded vehicle position (two decimals) and its public IP is visible to MET. No vehicle identifier is sent to MET. Forecast responses and rounded positions are cached in local Home Assistant storage. Disabling MET prevents future authorized requests for the profile; it does not recall already transmitted data. Outdoor temperature is not cabin temperature. Without usable data, the temperature rule skips preconditioning unless the activity explicitly bypasses that rule; it does not bypass safety.

Weather data: Norwegian Meteorological Institute, [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/). VCS selects forecast timesteps and rounds coordinates; decisions are VCS-derived, not MET recommendations. Review [MET terms](https://docs.api.met.no/doc/TermsOfService.html). Project contact is the public GitHub issue tracker. Review the MET terms before enabling the optional weather feature.

## Reporting issues

Report reproducible problems with Home Assistant and VCS versions, operating mode, relevant sanitized log excerpts and steps. Do not post vehicle identifiers, addresses, GPS coordinates, authentication credentials or unredacted diagnostic files.

## License

VCS software and original project documentation are licensed under the [MIT License](LICENSE), approved by the owner. Third-party material and weather data remain subject to their own terms. The public repository is separate from the private development archive.
