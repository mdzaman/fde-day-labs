# Handoff (capstone, phase 6: 7 minutes). The client must be able to run this alone.

## Runbook
    docker compose up -d                       # start the stack
    make evals                                 # eval gate; must stay at or above baseline
    make pins                                  # images pinned by digest

## Owners
| Area | Owner |
|---|---|
| Model and gateway | |
| Evals | |
| Runtime approvals | |
| Incidents | |

## Rollback
    docker compose down && git checkout <last-good-tag> && docker compose up -d
Prompt, skill and model changes count as releases and re-run the eval gate.

## Risk register (OWASP ASI01–ASI10)
| Risk | Control | Owner | Status |
|---|---|---|---|

## Teach-back
The client-role learner runs the eval and the approval flow without help: [ ] done
