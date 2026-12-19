# CIO production ownership pack

Source: UK Contracts Finder OCDS API (https://www.contractsfinder.service.gov.uk/Published/Notices/OCDS/Search?publishedFrom=2026-09-20T19%3A28%3A16&publishedTo=2026-12-19T19%3A28%3A16&stage=planning%2Ctender%2Caward)
Retrieved: 2026-12-19T19:29:19.696863Z - pages fetched: 30
Live signals: 10 from 3000 notices scanned. This pack is a deployment ownership template anchored on live public notices. It is not a real CIO role, budget approval or vendor commitment.

## Total cost of ownership - 5 year whole-life view

Anchor: median published contract value GBP 750,800 across 10 live signals with a value (0 publish none). Range GBP 60,768 to GBP 3,388,614. Scenario lines are that median multiplied by labelled planning factors. Replace every factor with quoted costs before any commitment.

| Cost line | Low | Base | High |
|---|---:|---:|---:|
| implementation | GBP 450,480 | GBP 750,800 | GBP 1,201,281 |
| licences 5yr | GBP 600,640 | GBP 900,960 | GBP 1,351,441 |
| internal change | GBP 187,700 | GBP 300,320 | GBP 488,020 |
| training | GBP 60,064 | GBP 90,096 | GBP 150,160 |
| hypercare support | GBP 150,160 | GBP 225,240 | GBP 337,860 |
| exit transition | GBP 37,540 | GBP 60,064 | GBP 112,620 |
| **5 year total** | **GBP 1,486,585** | **GBP 2,327,481** | **GBP 3,641,382** |

Planning factors as multiples of the median published value: low total x1.98; base total x3.10; high total x4.85.

## Benefits register - measure, do not assume

| Benefit | Measure | Owner | Baseline method | Target rule |
|---|---|---|---|---|
| Finance close | working days to month-end close | Finance Director | measure last 3 closes before go-live | target set from baseline, reviewed monthly |
| Payroll accuracy | payroll corrections per 1,000 payslips | Head of HR | measure last 3 payroll runs | target set from baseline, reviewed each run |
| Adoption | weekly active users over licensed users | Business change lead | legacy system usage in final quarter | ramp agreed per department, reviewed weekly |
| Support load | tickets per 100 users per month by category | Service owner | legacy ticket volumes, same categories | hypercare exit only when at or below baseline |
| Audit and control | audit findings and segregation-of-duties conflicts open | CIO | last audit findings register | zero critical conflicts at go-live gate |
| Data quality | master-data records failing validation rules | Data owner | profile source data before migration rehearsal | zero critical failures in migrated balances |

No saving percentage is claimed here. Benefits are only real once a baseline is measured and the same measure moves after go-live.

## RACI

| Decision or activity | Responsible | Accountable | Consulted | Informed |
|---|---|---|---|---|
| Investment decision and go or no-go gate | CIO | Chief Executive | Finance Director, programme board | all staff |
| Scope and process design | Programme director | CIO | finance, HR and procurement leads | service managers |
| Data migration and reconciliation | Data lead | CIO | finance and payroll owners | audit |
| Vendor selection and contract | Commercial lead | CIO | legal, security, finance | programme board |
| Security, access and segregation of duties | CISO | CIO | internal audit | all users |
| Training and adoption | Business change lead | Programme director | super-users | line managers |
| Cutover and rollback decision | Programme director | CIO | vendor lead, service owner | whole organisation |
| Service operation and SLO reporting | Service owner | CIO | vendor support | users |

## Vendor scoring - evidence or no score

Weights sum to 100. Scores run 0 to 5 and the scoring engine refuses any score without evidence text. Any criterion scored 1 or below is a red flag that must be remediated or the vendor excluded before shortlist.

| Criterion | Weight | Evidence required |
|---|---:|---|
| functional fit | 25 | scripted demo against real scenarios, fit-gap log |
| implementation evidence | 20 | two comparable live references, named team CVs |
| data migration | 15 | rehearsal plan, reconciliation method, cutover timing proof |
| security and access | 15 | access model, segregation of duties, penetration test summary |
| whole-life cost | 15 | 5 year priced schedule including exit, indexation capped |
| exit and portability | 10 | data export format tested, exit assistance terms |

## Market signals behind this pack

- workday: 3 live signal(s)
- data migration: 2 live signal(s)
- finance system: 2 live signal(s)
- crm: 1 live signal(s)
- customer relationship management: 1 live signal(s)
- dynamics 365: 1 live signal(s)
- microsoft dynamics: 1 live signal(s)
- sap: 1 live signal(s)

## Risk register from live feed evidence

- award criteria absent from feed: 10 signal(s) - owner CIO, review at each gate
- already awarded: 9 signal(s) - owner CIO, review at each gate
- no documents in feed: 9 signal(s) - owner CIO, review at each gate
- deadline already passed: 9 signal(s) - owner CIO, review at each gate
- thin scope description: 1 signal(s) - owner CIO, review at each gate

## Service levels and error budget

| SLO | Target | Window | Error budget |
|---|---:|---:|---:|
| intelligence run success | 99.0% | 30 days | 432 minutes |
| live data freshness under 24 hours | 95.0% | 30 days | 2,160 minutes |
| brief published after successful run | 99.5% | 30 days | 216 minutes |

Burn rate above 1.0 freezes non-essential change until the budget recovers. Burn rate above 2.0 escalates to the CIO the same day.

## Runbook

### Daily
- Check the scheduled run succeeded and the brief retrieval timestamp is under 24 hours old.
- Review new PURSUE signals by human eye before any outreach or commitment.

### Incident severities
- Sev 1: wrong figures published or service down. Stop publication, correct, notify CIO within 1 hour.
- Sev 2: live source failing or schema drift. Loud failure is correct behaviour, never publish stale data as live.
- Sev 3: single notice malformed. Log, skip only that record, review pattern weekly.

### Go or no-go gates
- Gate 1 qualify: sponsor, budget holder and incumbent contract end confirmed in writing.
- Gate 2 design: fit-gap signed, migration rehearsal reconciled, security model approved.
- Gate 3 cutover: migrated balances agree, payroll parallel run clean, rollback rehearsed, support rota staffed.
- Any gate failing means no-go. A date never overrides a failed gate.

### Rollback
- Keep legacy read-only access and the last reconciled extract until hypercare exit.
- Rollback trigger and decision owner are named before cutover weekend, not during it.

## Honest limits

- TCO scenarios are planning arithmetic on published values, not quotes, forecasts or approved budgets.
- Public notices show intent and timing, not internal readiness or vendor performance.
- Vendor scoring needs reviewer evidence; this pack deliberately contains no invented vendor scores.
