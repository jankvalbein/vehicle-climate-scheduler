# Vehicle Climate Scheduler (VCS)

![Vehicle Climate Scheduler — smart climate scheduling for Home Assistant](docs/assets/banner.jpg)

Vehicle Climate Scheduler is a custom Home Assistant integration for scheduling electric vehicle cabin preconditioning around planned departures. It uses Home Assistant vehicle integrations; it does not communicate directly with the vehicle manufacturer's API.

**Release status:** Version 0.1.20 addresses the Marketplace review feedback on asynchronous timezone loading. Version 0.1.19 combines clearer session history, vacation scheduling and international holiday calendars. Local Marketplace upgrade acceptance of 0.1.19 and 0.1.20 is pending. Version 0.1.18 passed the owner's local acceptance, including existing data preservation, permanent deletion, simulation, and Norwegian Bokmål, Danish and English dashboard language tests. Physical operation remains a supervised Škoda pilot; compatibility with other vehicle integrations is not yet verified.

## Features

### Plan around your everyday life

- Schedule cabin preconditioning before a planned departure, with a configurable target temperature and preconditioning duration.
- Create one-off departures or weekly recurring activities on selected weekdays, optionally with an end date.
- Manage multiple vehicles independently, with separate profiles, defaults, timezones and scheduling rules.
- Plan outbound and return journeys in a single activity, including a return on the following day. Each leg has its own departure and calculated climate start time.
- Automatically skip public holidays in recurring activities. Norway retains its original calendar; version 0.1.19 adds independent public-holiday calendars for Denmark, Sweden, Germany, France, Spain, Italy, the United Kingdom (individual nations) and the United States (federal).
- Choose which holidays apply to each vehicle, and override the holiday policy for individual recurring activities: skip holidays, include all holidays, or allow selected holidays. One-off activities remain intentional departures.
- Define named vacation periods per vehicle, with inclusive dates. Choose whether each activity runs only outside vacations, also during vacations, or only during a selected vacation.
- Pause a recurring series for a date range, disable or re-enable activities, and cancel or restore a single date or one or both round-trip legs without deleting the series.
- Permanently delete an entire one-off or recurring activity, including both round-trip legs, with explicit confirmation and retained execution history.

### Monitor and manage your schedules

- See the next five upcoming departures, manage activities and inspect execution and decision history in the bundled dashboard card.
- Hide inactive departures by default and reveal them when needed.
- Preview planned departure and climate start times before saving.
- Expose a native Home Assistant departure calendar for each vehicle profile.
- Use the dashboard card and native Home Assistant configuration dialogs; the dashboard resource is automatically registered on storage-managed dashboards.
- The dashboard follows the current user's Home Assistant language: English, Norwegian Bokmål, Swedish, Danish, German, French, Spanish and Italian, with English fallback. Native calendar leg labels use the system language; user-defined names and previously recorded history are preserved.

### Climate decisions and safeguards

- Optionally skip unnecessary preconditioning based on outdoor temperature using a Home Assistant temperature source or explicitly enabled MET forecasts. An activity can override the temperature rule without bypassing safety controls.
- Use simulation and adapter preview to inspect scheduling behaviour before enabling physical operation.
- Control scheduling with a per-profile safety inhibit and an optional Home Assistant guard entity.
- Distinguish confirmed start and stop, stop-only confirmation, uncertainty and skipped departures in execution history. Temperature decisions are separate from actual vehicle feedback.
- Inspect execution and confirmation status, including uncertain results; cancellation, pausing or deletion does not stop an already active climate session.
- Physical climate scheduling is currently limited to the supervised pilot using the official Škoda integration.

### Public holidays and calendar jurisdiction

For example, a Monday-to-Friday work commute can automatically omit a departure on Maundy Thursday, Good Friday, Easter Monday, May 1 or May 17. You can still schedule a one-off journey on a holiday, or allow a selected holiday for a recurring activity. Version 0.1.18 supports Norway only. In 0.1.19, select the holiday jurisdiction in the vehicle profile independently of language and timezone. Additional calendars use offline data for 2020–2100; future dates are projections and regional or employer-specific holidays are not included unless explicitly stated. See [calendar scope and update policy](docs/holiday-calendars.md). Holiday rules for round trips follow the outbound date, even when the return is the next day.

## Installation

Requires Home Assistant 2026.11.0 or later (the package's declared minimum; the tested HA framework is separately recorded in CI) and the built-in Marketplace.

Vehicle Climate Scheduler is listed in the default Marketplace catalog. No manual repository registration is needed once the updated catalog is available in your Home Assistant installation.

1. Open **Settings > Marketplace** in Home Assistant.
2. Search for **Vehicle Climate Scheduler**.
3. Open the integration, install the latest published release and restart Home Assistant.
4. Continue with [Get started](#get-started) below.

<!-- ha-marketplace:exclude-start -->
[![Open Vehicle Climate Scheduler in your Home Assistant Marketplace](https://my.home-assistant.io/badges/marketplace_repository.svg)](https://my.home-assistant.io/redirect/marketplace_repository/?owner=jankvalbein&repository=vehicle-climate-scheduler&category=integration)

If the integration does not yet appear in your Marketplace search results, the updated catalog may not have reached your installation. As a fallback, open **Settings > Marketplace > Add from link**, enter `https://github.com/jankvalbein/vehicle-climate-scheduler`, and select Integration if asked. Connect GitHub when prompted.
<!-- ha-marketplace:exclude-end -->

Subsequent releases can be installed through Marketplace without adding the repository again.

For an existing VCS installation, back up Home Assistant, inhibit physical scheduling for each profile, and independently verify that vehicle climate is off before installing. Do not remove existing VCS configuration entries or storage. Verify that Marketplace uses the same integration domain and directory. After restart refresh the browser and check the version, profiles, activities, calendar, history, safety state and dashboard resource. Do not enable physical operation if anything is missing or mismatched. Restore the backup if migration fails.

## Get started

1. In Settings > Devices & services, add Vehicle Climate Scheduler.
2. Create a vehicle profile or a simulation-only profile. Select the correct supported Home Assistant vehicle device if available.
3. Configure the profile's timezone, country, temperature and duration. Start in Simulation.
4. Add the Vehicle Climate Scheduler dashboard card. Its type is `custom:vehicle-climate-scheduler-card`. Storage-managed dashboard resources are registered by the integration; YAML-mode dashboard resources require manual setup.
5. Create a departure and inspect the upcoming departures and history. Validate simulation before considering physical mode.

### Choose an operating mode

Open **Settings > Devices & services > Vehicle Climate Scheduler**, select the vehicle profile and open its settings.

| Mode | What it does |
| --- | --- |
| Disabled | Stops automatic scheduling for the profile; saved activities remain available. |
| Simulation | Evaluates scheduled occurrences and records simulated results without sending climate commands. |
| Adapter preview | Checks the selected vehicle adapter and plans commands without sending them. Useful before enabling physical control. |
| Physical climate scheduling (Škoda pilot) | Allows real commands only after explicit approval and the safety and eligibility checks below. |

A successful simulation or adapter preview is not proof that a real vehicle accepts commands. For the official Škoda pilot, physical preconditioning duration must be 10–30 minutes and vehicle status confirmation can take up to six minutes. Start with a supervised test using a correctly bound vehicle. Check its actual climate state independently.

### Safety inhibit and external safety sensor

The **Safety inhibit** is a native Home Assistant switch on each configured vehicle profile, not the vehicle's climate switch. Find it among the entities of the VCS profile under **Settings > Devices & services**. It provides a separate manual permission control for physical scheduling.

| Safety inhibit | Meaning |
| --- | --- |
| **On** | Physical scheduling is blocked. This is the initial state for a newly configured profile. |
| **Off** | Physical scheduling may proceed if live mode is approved and all other checks pass. It does not turn the vehicle climate on immediately. |

The last explicitly saved inhibit state is retained across restart or reload for the same binding. Reconfiguring the vehicle resets the inhibit. Do not assume a restart makes an authorized profile safe or proves that a previous climate session has stopped.

An optional **External safety sensor** adds another condition. Select a suitable Home Assistant binary sensor in vehicle settings, for example a reliable vehicle-in-use sensor whose state is `on` when the vehicle must not be controlled. Only a reported `off` permits automatic operation; `on`, unknown, unavailable or missing blocks it. If no sensor is selected, the native inhibit still applies. Verify the meaning of the actual sensor states before enabling live mode; a reported `off` is not proof of safe parking or absence of occupants.

**Important:** turning the inhibit on, changing the external sensor to a blocking state or losing session continuity can also prevent VCS from sending an automatic stop command. VCS relinquishes automatic control when it can no longer safely retain it. The switch is not an emergency stop. If climate is already running or uncertain, check the vehicle/app and stop it manually when appropriate. VCS does not automatically retry uncertain commands. Home Assistant may show a persistent notification requesting a manual check.

### Plan departures, holidays and vacations

Enter the time you intend to **depart**, not the time you want heating or cooling to start. For example, a 07:30 departure with a 20-minute duration has a planned climate start of 07:10. Review both times in the preview. Each profile uses its own timezone; the timezone cannot be changed while that profile contains activities.

Use a recurring activity for a regular commute or weekly appointment, and one-off activities for exceptions. To avoid changing the whole series, cancel an individual occurrence or pause the series for a date range. Restore cancelled occurrences or end the pause when needed. Permanent deletion removes the activity but retains its history. These scheduling actions do not stop climate that is already running.

Public-holiday rules apply to recurring activities and use the profile's selected jurisdiction rather than the dashboard language. A one-off departure is not automatically excluded on a public holiday. For a recurring holiday trip, explicitly allow holidays if it should run on those dates.

Create a named vacation under **Vacations** in the vehicle dashboard card, then choose **Vacation scheduling** when editing an activity:

| Activity setting | When the activity can run |
| --- | --- |
| Outside vacation only (default) | Outside all vacation periods for this vehicle. |
| Also during vacation | Both inside and outside vacation periods. |
| Only during selected vacation | Only during the chosen named vacation. |

For example, create a summer vacation covering weeks 29–32 to skip the normal commute without deleting it. For a winter holiday in the mountains, define a separate vacation-only activity for the days you expect to use the car. A regular activity that should continue during every vacation can use **Also during vacation**.

The dates are inclusive and apply to each leg's local departure date, including next-day returns. Holiday rules still apply independently; vacation eligibility does not bypass holiday, temperature or safety restrictions. Removing a vacation removes that period's restriction, but activities linked only to the deleted vacation remain inactive until edited. Other vacation periods still apply.

### Round-trip planning

Select **Add return** in the activity editor and enter a return departure time. Choose same day or next day explicitly. Both legs share profile, temperature, preconditioning duration, weekly recurrence, and holiday rules. The outbound date defines the shared occurrence, including for overnight returns. The overview and history identify individual departures; either leg or both can be cancelled before their planned climate starts. Existing independently planned trips remain unchanged. A session already started is not stopped by cancellation, and overlapping windows do not preempt a running session.

Before rolling back, inhibit physical scheduling and restore the pre-upgrade Home Assistant backup rather than using an older build with newer activity data. Version 0.1.18 does not understand vacation-only activities or international holiday jurisdictions; downgrading code alone can change when a departure is eligible. Older versions may also not understand return-leg fields or leg-specific cancellation state.

Do not use an unsupported vehicle as a physical test. Official Škoda is the only current physical pilot. Other choices exposed by the setup flow must not be interpreted as live-control support. Live mode requires explicit approval and current safety checks. No physical command is guaranteed to be accepted, confirmed or stopped by the vehicle. Verify actual climate state via the vehicle/app when results are uncertain. Do not use VCS safety controls as evidence of vehicle occupancy or safe parking. Do not leave an uncertain session unattended. A pause, cancellation or disable changes scheduling, not an already active session.

## Temperature-based preconditioning

Choose a temperature policy in the vehicle settings. This rule is optional and uses **outdoor temperature, not measured cabin temperature**.

| Temperature policy | Suitable use |
| --- | --- |
| Always precondition | No outdoor-temperature filter; all other scheduling and safety rules still apply. |
| Fixed temperature source | A Home Assistant outdoor temperature sensor or weather entity, used regardless of vehicle location. Best if the vehicle is normally at that location. |
| Temperature by HA zone | Use a separately selected local source for each mapped HA zone. Requires a vehicle tracker. Unmapped or ambiguous locations do not fall back to the home temperature. |
| Automatic weather at vehicle location (MET) | Uses forecast data based on the last reported vehicle position. Requires a tracker and explicit consent; see privacy information below. |

**Example:** target 23 °C, tolerance 10 °C. The absolute difference between the target and the outdoor source must be greater than 10 °C to permit preconditioning.

| Outdoor temperature | Difference | Temperature decision |
| --- | --- | --- |
| 5 °C | 18 °C | Permit |
| 13 °C | 10 °C | Skip |
| 20 °C | 3 °C | Skip |
| 33 °C | 10 °C | Skip |
| 35 °C | 12 °C | Permit |

This comparison works in both directions, for heating and cooling. Missing, invalid or stale temperature information prevents preconditioning when the rule is enabled. An individual departure can explicitly override the temperature rule, for example when you need to defog the windows, but it never overrides safety, vacation or holiday restrictions.

## Understand execution history

Expand a history entry to see the planned climate start, recorded execution, reported start confirmation, stop request and reported stop confirmation when available. The temperature decision explains why a departure was eligible or skipped; it does not establish that the vehicle actually heated or cooled.

| History result | Interpretation |
| --- | --- |
| Climate start and stop reported confirmed | The vehicle integration reported both a start and a stop. This is not proof that the requested cabin temperature was reached. |
| Climate reported off | An off state was reported; by itself, it does not establish that climate started successfully. |
| Already off | Climate was already reported off when checked. It does not prove that VCS stopped it. |
| Climate action returned – vehicle unconfirmed / uncertain result | A Home Assistant action returned or confirmation was incomplete. Verify the actual vehicle state; do not interpret a returned action as successful heating. |
| Skipped | A rule or restriction prevented the scheduled attempt. Expand the entry for the reason. |
| Simulation / adapter preview | A non-physical result; no real climate command was sent. |

For example, a planned start at 06:10, start confirmed at 06:12, stop requested at 06:30 and stop confirmed at 06:32 means the integration reported a completed climate session. The timestamps reflect Home Assistant and vehicle integration reporting, not necessarily the exact moments the cabin system physically started or stopped. An action returning in 0.3 seconds is not the same as vehicle confirmation. No measured cabin temperature is implied.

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
