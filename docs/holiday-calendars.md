# Public holiday calendars (development branch)

VCS treats the holiday jurisdiction as an explicit setting per vehicle. Selecting a dashboard language or changing time zone does not select a jurisdiction. Existing Norwegian profiles preserve the original computed calendar, identifiers, exclusions, activities and stored history.

| Jurisdiction | Scope |
| --- | --- |
| Norway (NO) | Original VCS national rules |
| Denmark (DK), Sweden (SE) | National public holidays |
| Germany (DE), France (FR), Spain (ES), Italy (IT) | National public holidays, not regional or municipal holidays |
| United Kingdom (GB-ENG, GB-WLS, GB-SCT, GB-NIR) | Individual England, Wales, Scotland and Northern Ireland bank-holiday calendars |
| United States (US) | Federal public holidays, not state or employer-specific holidays |

## Source and range

The additional calendars are generated from [Python holidays](https://holidays.readthedocs.io/) (version 0.111, MIT; attribution and license are packaged in `holiday_data/LICENSE`). Home Assistant also uses this maintained library for its [Workday](https://www.home-assistant.io/integrations/workday/) integration. VCS uses the public category, English canonical identity, local names where available, and observed dates. The provider is used only during development and CI, not as a runtime dependency or network service.

The additional calendars cover 2020 through 2100, inclusive. Future dates are calculated projections under the source's current rules; legislation and special one-time holidays can change. Data availability does not imply every individual workplace is closed. For years outside the generated range, the UI reports unavailable data. Holiday-sensitive recurring starts fail closed for those dates; intentional one-off and include-all activities retain their existing semantics.

Representative substitute dates were checked against the official [UK bank holiday list](https://www.gov.uk/bank-holidays) and [US OPM federal holiday schedule](https://www.opm.gov/policy-data-oversight/pay-leave/federal-holidays/). The package is based on the maintained provider, not an independent legal audit of every date or jurisdiction.

## Identity and profile isolation

Norwegian legacy identifiers are intentionally preserved without migration, because changing them could alter saved exceptions. International identifiers are qualified by jurisdiction and independent of UI language. An actual holiday and its substitute day share one identity (the UI marks substitute days). Coincident holidays remain distinct. Country changes retain dormant exceptions; changing back restores them, and foreign IDs cannot grant exceptions to another jurisdiction. Provider English-name changes must be reviewed when updating data; preserve old IDs via explicit aliases or migrations rather than changing them silently.

The holiday filter retains existing recurrence semantics: only recurring activities are automatically subject to holiday policies, and round trips follow the outbound date. The vacation filter independently follows the actual local date of each leg. Neither feature bypasses temperature or physical safety rules.

## Maintenance

Run `python -m pip install holidays==0.111` and `python tools/build_holiday_data.py` to reproduce the bundled data. CI verifies byte-for-byte reproducibility. To update the provider, review legal changes, data diffs, identity compatibility and the supported year range, then update the pinned generator and rerun CI. No holiday data download is required by the installed integration.
