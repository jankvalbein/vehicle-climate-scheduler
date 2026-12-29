# 0.1.19 local acceptance (unpublished candidate)

Use the CI artifact `vcs-marketplace-package` from the exact candidate commit, not the published 0.1.18 release. Prefer an isolated HA instance with no vehicle credentials or physical adapters. For an existing HA instance, first inhibit every physical profile, independently verify climate is off, and take a verified pre-upgrade backup including VCS configuration and storage. Do not delete config entries. Do not install a partial package. Do not reenable physical operation during these checks.

| Check | Expected |
| --- | --- |
| Versions and existing data | Integration and card show 0.1.19; existing profiles, activities, history and Norwegian holiday rules remain intact. |
| Vacation default | A normal recurring work trip skips a date inside an inclusive vacation range, but runs outside it. |
| Vacation override | An activity marked also during vacations remains eligible on both sides of the range, subject to other rules. |
| Vacation-only | An activity tied to a named period is eligible only within that period. Deleting the period leaves it inactive. |
| Round trip crossing midnight | Vacation eligibility follows each leg's local departure date. |
| Country versus language | Change a disposable profile to Denmark; switching HA language does not change its holiday jurisdiction. Confirm national holiday decisions and that switching back retains Norwegian selections. |
| History | Existing confirmed start and stop show a clear outcome. Stop-only confirmation must never imply confirmed start. Check temperature-policy reason separately from vehicle feedback and verify vacation skips state that no command was sent. |
| Simulation and safety | Exercise eligible and skipped departures in simulation. No physical command is sent. Permanent deletion, cancellation and language switching remain functional. |

Record pass/fail and sanitized evidence. For rollback, keep physical scheduling inhibited and restore the pre-upgrade backup rather than downgrading code alone. Newly stored vacation-only rules and country codes are not understood by 0.1.18. On isolated test systems, discard the disposable instance instead. Physical pilot reactivation and public release are separate approval decisions.
