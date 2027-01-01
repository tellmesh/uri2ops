# Ticket 007: Verify URI2Ops package provenance and wheel module parity offline (PLF-44656)

- **ID**: ticket-007
- **Owner**: unresolved:human
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2027-01-01

## Goal and scope

Dependency for PLF-44648 (#9). The live wellmanifest/python distribution lifecycle requires an offline version_probe.probe() with source, install and wheel evidence. No probe exists in this package and the CLI ticket owns the entry point and dispatch tests only. Provide the independent package module without invoking an operator or changing releases.

SESSION_EXECUTION_AUTHORIZATION under the owner request to repair ServiceRadar URI dependencies and submit the scoped revision for independent validation. PLF-44656 owns only the two paths listed in this ticket. No release, live providers or device access.

## Acceptance criteria

- [x] AC-01: Return source version, local Git revision when available, installed version and editable state, plus newest local package wheel, size, modification time and verification result. Represent missing facts explicitly.
- [x] AC-02: Compare every package Python module byte for byte. Test content drift, missing or surplus members, malformed archive, version differences, absent Git and absent artifacts without network, browser, device or provider operations.
- [x] AC-03: Run the isolated project suite, test a real local wheel and submit the module through the independent Validator. CLI wiring remains in #9.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 56/100 |
| Complexity | M |
| Estimated effort | 59 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
