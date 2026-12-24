# What becomes of a finding

Every finding ends in exactly one of these. Recording it takes seconds, and it is the only way to learn which reviewer to believe.

| Result | Meaning | Who may decide |
|---|---|---|
| `fixed` | Real, and corrected in this change | The AI |
| `deferred` | Real, and tracked as its own piece of work | The AI for low and medium findings, with a link to that work. **A person for high ones** |
| `already_fixed` | Gone by the time anyone looked, so nobody could confirm it. Not counted for or against the reviewer. | The AI |
| `false_positive` | The reviewer was wrong. Say how that was checked. | The AI, with evidence |
| `risk_accepted` | Real, and left alone on purpose | **A person, always** |
| `needs_person` | A question of scope, policy or taste | **A person, always** |

The marked rows matter most. An AI that can wave through a real problem will eventually do it to finish the job.

Each result is one line in a file:

```json
{"id": "f001", "change": 101, "round": 1, "reviewer": "vendor-a", "severity": "high", "result": "fixed", "summary": "Retry could send the invoice twice"}
```

A deferred finding also needs a `link`. An accepted risk, or a high finding that's put off, also needs `approved_by`. [`review_report.py`](review_report.py) reads the file, and refuses one where those are missing.
