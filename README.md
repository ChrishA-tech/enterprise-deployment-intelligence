# Enterprise Deployment Intelligence

Live ERP and enterprise-system deployment readiness intelligence from UK public procurement notices, ending in a CIO brief with a 30-60-90 readiness plan and a CIO production ownership pack.

## Data source and retrieval

- Source: UK Contracts Finder OCDS API, `https://www.contractsfinder.service.gov.uk/Published/Notices/OCDS/Search`, Open Government Licence v3.
- Data is fetched live at run time. No fallback data and no synthetic project data. Tiny test fixtures are labelled test-only and never presented as results.
- Every run records source URL, pages fetched and retrieval timestamp in `outputs/summary.json` and at the top of `outputs/cio-brief.md`.

## What it does

1. Fetches planning, tender and award notices for a configurable window, following OCDS pagination.
2. Detects ERP deployment signals: ERP, SAP, Oracle Fusion, Workday, Dynamics 365, NetSuite, finance, HR, payroll and CRM systems, implementation, systems integration and data migration.
3. Scores deployment readiness out of 100 from stage, published value, documents, lots, award criteria, scope detail and deadline runway. Bands are PURSUE, QUALIFY and WATCH.
4. Writes a CIO brief in Markdown, an HTML dashboard, CSV opportunities and JSON summary with full provenance.
5. Builds a CIO production ownership pack: 5 year whole-life TCO scenarios anchored on live published values with labelled planning factors, benefits register with baseline methods, RACI, evidence-backed vendor scoring engine, SLOs with error budgets and burn rate, risk register, incident severities, go or no-go gates and rollback runbook.
6. Turns aggregate market signals and risks into a 30-60-90 plan: qualify and de-risk, design and prove, mobilise with a go or no-go gate.

Scores are transparent triage aids, not win probabilities. Public notices show intent and timing, not internal readiness, incumbent performance or budget approval.

## Verified live run

Run on 2026-12-19, retrieved 2026-12-19T16:48:56Z, 30 pages:

- 3,000 notices scanned, 141 duplicate ocids skipped, 10 ERP deployment signals found.
- 1 PURSUE, 0 QUALIFY, 9 WATCH. Nine of ten signals were already awarded, so the honest headline is a thin live pipeline in this window, not a rich one.
- Strongest signal: Bedford College CRM platform tender, readiness 89, GBP 800,000, deadline 2027-01-11, matched CRM and data migration.
- Awarded market evidence included Dynamics 365 finance transformation, Workday implementation partner and licences, SAP platform scheduling, finance system and HR/payroll system awards.
- Ownership pack live run 2026-12-19, retrieved 2026-12-19T19:29:19Z: median published value GBP 750,800 across 10 signals, 5 year TCO scenarios GBP 1,486,585 low, GBP 2,327,481 base, GBP 3,641,382 high. These are planning arithmetic on published values, not quotes or approved budgets. No vendor scores are invented; the scoring engine refuses scores without evidence text.
- Tests: 20 passed.

## Run it

```bash
PYTHONPATH=src python3 -m enterprise_deployment --days 90 --max-pages 30 --out outputs
python3 -m pytest -q
```

Python 3.11 or newer, standard library only at run time.

## Error handling

- Named errors with stable codes: `source_unavailable`, `schema_drift`, `invalid_window`, `output_unavailable`, `invalid_assumption` for TCO factors, vendor scores without evidence, bad weights and invalid SLO inputs. TCO refuses to run when no live signal publishes a value.
- Retries with exponential backoff on timeouts, connection failures, HTTP 408, 429 and 5xx. Other HTTP errors fail immediately.
- Per-request timeout, validated window, page and retry bounds, and a host allowlist so pagination cannot redirect the client elsewhere.
- Schema validation: payload must be an object with a releases list of objects and well-formed pagination links, otherwise the run fails loudly.
- No fallback data anywhere. A failed fetch produces an error and exit code 2, never a stale or invented brief.

## Error analysis and limitations

- Feed sparsity is the main risk: in the verified run, award criteria were absent for 10 of 10 signals and documents absent for 9 of 10, so readiness rests heavily on stage, value and deadline.
- Keyword matching catches tangential mentions. An employee engagement survey mentioning Workday and a fire-service system renewal matched deployment terms, which is why human review of every PURSUE signal stays mandatory and vendor-only mentions now need deployment context.
- Duplicate ocids are common across pages and stages: 141 of 3,000 records. Deduplication keeps the first release seen, which can keep an older stage if pagination order changes.
- Values and deadlines are as published at retrieval time and can change by corrigendum. Full tender documents must be read before any commitment.
- The scan covers the most recent pages in the window, not every notice in 90 days. Page count is recorded so coverage is never overstated.

## Architecture

Typed, modular, standard-library-only Python: `client.py` live fetch and validation, `scoring.py` signal detection and readiness, `brief.py` CIO brief and dashboard, `ownership.py` TCO, benefits, RACI, vendor scoring, SLO and runbook pack, `cli.py` orchestration and outputs, `errors.py` named errors. CI runs the test suite on every push and pull request.

## Licence

MIT.
