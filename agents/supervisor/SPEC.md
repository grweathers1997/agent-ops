# Supervisor + Triage (cut agent)

## Inputs
- All files in `ledger/`
- `checkins/YYYY-WW.md` — George's weekly 30-second check-in (hours per project)
- Repo activity across his GitHub repos (commits, open PRs, stale labels)

## Weekly triage score, per project
| Field | Source |
|---|---|
| Hours this week | check-in |
| $ in / $ out to date | check-in or ledger |
| Last real progress | repo activity or check-in note |
| Days stalled | computed |
| Verdict flag | KEEP / WATCH / CUT-CANDIDATE |

CUT-CANDIDATE when: stalled ≥30 days, or hours > 0 with no measurable output for 4 weeks.
The agent flags; George decides.

## Known bias guard
Projects without a repo leave no digital trail. If a project has no check-in entry, it is scored UNKNOWN — never assumed healthy.

## Output
`ledger/weekly-digest.md`: one line per project, then exceptions. `needs-george` only if a CUT-CANDIDATE or a cross-agent conflict appears.
