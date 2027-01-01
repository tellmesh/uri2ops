# Ticket 002: Adopt native governance for the URI2Ops dependency (PLF-44632)

- **ID**: ticket-002
- **Owner**: codex
- **Status**: IN_PROGRESS
- **Workflow state**: PUBLICATION
- **Created**: 2027-01-01

## Goal and scope

Enable governed work on the archive compatibility problem in [#3](https://github.com/tellmesh/uri2ops/issues/3). This ticket implements [PLF-44632](https://github.com/tellmesh/uri2ops/issues/4) using the released installer. PLF-44612 owns the archive changes.

## Acceptance criteria

- [x] AC-01: Reproduce the published first adoption of wellmanifest/new-project v0.20.192 at the accepted base. Match the 140 files in the installer receipt.
- [x] AC-02: Verify the native allocator, ticket scope, lease and protected delivery checks. Keep application behavior and example inputs unchanged.

## Tracking boundary

This directory contains the minimal reviewed intent. Optional participant prose
and raw command logs are not required delivery output.

<!-- ticket-radar:start -->
## Ticket Radar

Initial planned-scope estimate; advisory only, not execution or merge approval.

| Measure | Initial assessment |
| --- | --- |
| Impact score | 76/100 |
| Complexity | L |
| Estimated effort | 228 min |
| Planning budget | 30 min |
| Split recommended | yes |

Diagnostics: RADAR-ACCEPTANCE-MISSING, RADAR-BUDGET-EXCEEDED.
<!-- ticket-radar:end -->
