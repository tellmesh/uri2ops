# Ticket 008: Document offline input failures and register the VERSION source (PLF-44647)

- **ID**: ticket-008
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2027-01-01

## Goal and scope

On 75b3bd0 Wellman reports GOV-LOGS-MISSING and PYTHON-GOAL-002. In the governance workstream add the Wellmanifest Logs error index, bounded guidance for dependency and missing fixture errors, a link from README to the new docs index once present, and track the existing VERSION file in Goal. Coordinate the README with #3 without duplicating its application tests. Do not change versions, runtime code or the adoption lock.

SESSION_EXECUTION_AUTHORIZATION under the owner request to repair ServiceRadar URI dependencies and submit the scoped revision for independent validation. PLF-44647 owns only the four paths listed in this ticket. No release, live providers or device access.

## Acceptance criteria

- [x] AC-01: Follow the live Logs policy. Record actionable diagnoses with redaction, offline recovery and evidence for the known absent dependencies and legacy external example paths.
- [x] AC-02: Keep all version entries and add VERSION under versioning.files. Compare the three existing version sources and rerun Wellman before and after the change.
- [x] AC-03: After the docs index lands, link it and the error index from README. Verify links and record independent review.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 52/100 |
| Complexity | M |
| Estimated effort | 53 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
