"""CIO brief and 30-60-90 deployment readiness plan generation."""
from __future__ import annotations
from collections import Counter
from .scoring import Opportunity

def _money(value):
    return "not published" if value is None else f"GBP {value:,.0f}"

def build_brief(items: list[Opportunity], stats: dict, provenance: dict) -> str:
    top = items[:10]
    terms = Counter(t for x in items for t in x.matched_terms)
    risks = Counter(r.split(",")[0] for x in items for r in x.risks)
    lines = ["# Enterprise Deployment Intelligence - CIO brief", "",
      f"Source: {provenance['source']} ({provenance['source_url']})",
      f"Retrieved: {provenance['retrieved_at']} - pages fetched: {provenance['pages_fetched']}", "",
      "## Executive summary", "",
      f"Scanned {stats['notices_scanned']} live notices and found {stats['erp_signals']} ERP and enterprise-system deployment signals: "
      f"{stats['pursue']} PURSUE, {stats['qualify']} QUALIFY and {stats['watch']} WATCH. "
      f"{stats['missing_value']} signals publish no value and {stats['awarded']} are already awarded, so readiness scores are triage aids, not win probabilities.", "",
      "## Strongest signals", "",
      "| Band | Readiness | Buyer | Opportunity | Stage | Value | Deadline | Matched terms |",
      "|---|---:|---|---|---|---|---|---|"]
    for x in top:
        lines.append(f"| {x.band} | {x.readiness} | {x.buyer} | {x.title} | {x.stage} | {_money(x.value_gbp)} | {x.deadline or 'not stated'} | {', '.join(x.matched_terms)} |")
    lines += ["", "## What the market is asking for", ""]
    lines += [f"- {term}: {count} signal(s)" for term, count in terms.most_common(10)] or ["- No ERP signal in this window."]
    lines += ["", "## Readiness risks to clear before committing", ""]
    lines += [f"- {risk}: {count} signal(s)" for risk, count in risks.most_common(8)] or ["- No material feed risk recorded."]
    lines += ["", "## 30-60-90 deployment readiness plan", "",
      "### Days 0-30 - qualify and de-risk",
      "- Confirm sponsor, budget holder, incumbent system and contract end date for every PURSUE signal.",
      "- Read full tender documents; the feed alone never proves scope, integrations or data quality.",
      "- Map finance, HR, payroll and procurement processes, data owners and migration volumes.",
      "- Agree success measures: close time, payroll accuracy, adoption, support tickets and audit findings.",
      "", "### Days 31-60 - design and prove",
      "- Run fit-gap workshops, integration inventory and a data-migration rehearsal on masked extracts.",
      "- Prototype the highest-risk workflow, security model and reporting pack with real users.",
      "- Price licences, implementation, training, hypercare and exit costs as one whole-life view.",
      "", "### Days 61-90 - mobilise",
      "- Lock governance, RAID log, cutover calendar, rollback criteria and named business owners.",
      "- Train super-users, freeze chart-of-accounts and master-data changes, rehearse cutover.",
      "- Go or no-go gate on migrated balances, payroll parallel run, access controls and support readiness.",
      "", "## Honest limits", "",
      "- Public notices show intent and timing, not internal readiness, incumbent performance or budget approval.",
      "- Keyword matching can miss renamed programmes and can catch tangential mentions; human review stays mandatory.",
      "- Values and deadlines are as published in the feed at retrieval time and can change by corrigendum.", ""]
    return "\n".join(lines)

def build_html(items: list[Opportunity], stats: dict, provenance: dict) -> str:
    rows = "".join(f"<tr><td>{x.band}</td><td>{x.readiness}</td><td>{x.buyer}</td><td>{x.title}</td><td>{x.stage}</td><td>{_money(x.value_gbp)}</td></tr>" for x in items[:25])
    return f"""<!doctype html><html lang="en"><head><meta charset="utf-8"><title>Enterprise Deployment Intelligence</title>
<style>body{{font-family:system-ui,sans-serif;margin:2rem;color:#14213d}}table{{border-collapse:collapse;width:100%}}th,td{{border:1px solid #ccd;padding:.5rem;text-align:left}}th{{background:#eef2ff}}</style></head>
<body><h1>Enterprise Deployment Intelligence</h1><p>Live source: {provenance['source']} - retrieved {provenance['retrieved_at']}</p>
<p>{stats['notices_scanned']} notices scanned, {stats['erp_signals']} ERP signals, {stats['pursue']} pursue, {stats['qualify']} qualify, {stats['watch']} watch.</p>
<table><thead><tr><th>Band</th><th>Readiness</th><th>Buyer</th><th>Opportunity</th><th>Stage</th><th>Value</th></tr></thead><tbody>{rows}</tbody></table>
<p>Scores are transparent triage aids, not win probabilities. Verify full tender documents before committing.</p></body></html>"""
