# Changelog

## 0.1.20 (asynchronous timezone handling)

- Validate timezones in the options flow with Home Assistant's asynchronous timezone helper, addressing Marketplace review #17506.
- Resolve the profile timezone asynchronously before platform setup and reuse the retained zone during recurring departure calculations; invalid stored timezone fails setup rather than silently changing schedule semantics.
- Add regression tests for invalid timezone input, asynchronous setup and recurrence without synchronous timezone lookup. No new scheduling features or stored-data changes.

## 0.1.19 (vacation planning, international holidays and history)

- Distinguish confirmed climate start and stop from stop-only confirmation and uncertain execution; clarify temperature-policy decisions and keep technical evidence available.
- Add named, inclusive vacation periods per vehicle, activity-specific vacation rules, and historical skipped-vacation outcomes. Round-trip legs use their own departure date for vacation checks.
- Add offline public-holiday calendars for Denmark, Sweden, Germany, France, Spain, Italy, the four UK nations and US federal holidays; retain the original Norwegian rules. Calendar jurisdiction is independent of language and timezone.
- Owner publication approval is complete; local Marketplace upgrade acceptance is pending. Physical operation remains a supervised Škoda pilot.

## 0.1.18 (activity deletion and localization)

- Permanently delete an entire activity, including both legs of round trips, with an explicit confirmation. Retain execution history and ongoing-session ownership; date-specific cancellation remains reversible.
- Follow the Home Assistant user language for the dashboard and system language for native calendar leg labels. Include English, Norwegian Bokmål, Swedish, Danish, German, French, Spanish and Italian; unsupported languages fall back to English in the dashboard.
- Localize generated labels, known planning validation errors, and undo feedback without rewriting activity names or historical records. Unexpected diagnostics remain available verbatim.
- Document vehicle compatibility requests. Local Marketplace upgrade acceptance passed, including Norwegian Bokmål, Danish and English; further fluent-speaker translation review remains welcome.

## 0.1.17 (round-trip planning)

- Plan outbound and return departures in one activity, with same-day or next-day return.
- Independently cancel or restore a leg, or control both legs together; keep the existing series pause and enable controls.
- Show both departures chronologically with distinct execution history; retain legacy activity identity and data.
- Add recurrence, calendar persistence, browser and mocked physical dispatch regressions. Physical pilot and local Marketplace acceptance remain pending.

## 0.1.16 (managed update verification)

- Document built-in Marketplace installation and upgrades, with a direct My Home Assistant link.
- Synchronize integration and dashboard versions for the first subsequent managed update test.
- No changes to scheduling, persisted data format, vehicle control, or safety logic. Local update acceptance is pending.

## 0.1.15 (early public distribution)

- Calendar-based vehicle climate scheduling, recurring departures, per-profile safety controls, optional ambient temperature policies, and a bundled dashboard card.
- Physical operation remains a supervised Škoda pilot.
- First managed distribution package; installation and upgrade acceptance pending.
- Include committed branding, vehicle category, MIT license and verified release ZIP.
