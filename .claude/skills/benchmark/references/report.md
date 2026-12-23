# Benchmark report format

`knowledge/benchmarks/YYYY-MM-DD-<topic>.md`, written as the steps happen:

```markdown
# Benchmark: <what we compared>

Date: YYYY-MM-DD
Goal it serves: <the goal in the cascade>
Status: measuring | reading | trialling | done

## Baseline
| Measure | Better | Mean | Spread | Runs | Method |
|---|---|---|---|---|---|
| pass rate | higher | 0.83 | 0.12 | 9 | skill-evals/<skill>/benchmark.json, <date> |

## Sources
| Example | Primary source | What it does differently |
|---|---|---|
| <project or vendor> | <link to its own docs or files> | <one line> |

## Gaps and causes
1. **<gap>.** Why? ... Why? ... Root cause: <cause>. Candidate change: <change>.

## Trials
### 1. <change>
- Plan: <expected effect on each measure>
- Before / after: <numbers, with files>
- compare.py: <verdict line>
- Decision: kept (lesson: knowledge/learned/<file>) | rejected

## Rejected
| Change | Source | Result | Reason |
|---|---|---|---|

## Spread
| Where else | Same gap? | Recommended change |
|---|---|---|
```

Keep the report factual: numbers, links and decisions. The reasoning behind each decision is one line.
