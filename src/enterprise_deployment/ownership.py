"""CIO production ownership pack: TCO, benefits, RACI, vendor scoring, SLOs, runbook.

Every money figure is either a published live notice value or a labelled
planning assumption applied to one. Assumptions are editable inputs, never
presented as observed market data. Vendor scores are never invented here:
the scoring engine validates evidence-backed scores supplied by reviewers.
"""
from __future__ import annotations

import statistics
from collections import Counter
from dataclasses import dataclass

from .errors import DeploymentIntelligenceError
from .scoring import Opportunity


class InvalidAssumptionError(DeploymentIntelligenceError):
    code = "invalid_assumption"


# Whole-life planning factors as multiples of the published contract value.
# Labelled assumptions for board discussion, to be replaced with quoted costs.
TCO_FACTORS = {
    "low": {"implementation": 0.60, "licences_5yr": 0.80, "internal_change": 0.25,
            "training": 0.08, "hypercare_support": 0.20, "exit_transition": 0.05},
    "base": {"implementation": 1.00, "licences_5yr": 1.20, "internal_change": 0.40,
             "training": 0.12, "hypercare_support": 0.30, "exit_transition": 0.08},
    "high": {"implementation": 1.60, "licences_5yr": 1.80, "internal_change": 0.65,
             "training": 0.20, "hypercare_support": 0.45, "exit_transition": 0.15},
}


def _check_factors(factors: dict) -> None:
    for scenario, parts in factors.items():
        for name, factor in parts.items():
            if not isinstance(factor, (int, float)) or factor < 0 or factor > 10:
                raise InvalidAssumptionError(
                    f"TCO factor {scenario}.{name} must be a number from 0 to 10, got {factor!r}")


def tco_model(items: list[Opportunity], factors: dict | None = None) -> dict:
    """Whole-life cost scenarios anchored on live published values only."""
    factors = factors or TCO_FACTORS
    _check_factors(factors)
    values = sorted(x.value_gbp for x in items if x.value_gbp is not None)
    if not values:
        raise InvalidAssumptionError(
            "no published contract values in the live signals, TCO cannot be anchored")
    anchor = {"signals_with_value": len(values), "signals_without_value": len(items) - len(values),
              "median_published_gbp": statistics.median(values),
              "mean_published_gbp": statistics.fmean(values),
              "min_published_gbp": values[0], "max_published_gbp": values[-1]}
    scenarios = {}
    for scenario, parts in factors.items():
        lines = {name: anchor["median_published_gbp"] * factor
                 for name, factor in parts.items()}
        scenarios[scenario] = {"lines_gbp": lines, "total_gbp": sum(lines.values()),
                               "total_multiple_of_median": sum(parts.values())}
    return {"anchor": anchor, "assumption_factors": factors, "scenarios": scenarios,
            "basis": "published live notice values x labelled planning factors, "
                     "replace factors with quoted costs before any commitment"}


BENEFITS = [
    ("Finance close", "working days to month-end close", "Finance Director",
     "measure last 3 closes before go-live", "target set from baseline, reviewed monthly"),
    ("Payroll accuracy", "payroll corrections per 1,000 payslips", "Head of HR",
     "measure last 3 payroll runs", "target set from baseline, reviewed each run"),
    ("Adoption", "weekly active users over licensed users", "Business change lead",
     "legacy system usage in final quarter", "ramp agreed per department, reviewed weekly"),
    ("Support load", "tickets per 100 users per month by category", "Service owner",
     "legacy ticket volumes, same categories", "hypercare exit only when at or below baseline"),
    ("Audit and control", "audit findings and segregation-of-duties conflicts open", "CIO",
     "last audit findings register", "zero critical conflicts at go-live gate"),
    ("Data quality", "master-data records failing validation rules", "Data owner",
     "profile source data before migration rehearsal", "zero critical failures in migrated balances"),
]


RACI = [
    ("Investment decision and go or no-go gate", "CIO", "Chief Executive", "Finance Director, programme board", "all staff"),
    ("Scope and process design", "Programme director", "CIO", "finance, HR and procurement leads", "service managers"),
    ("Data migration and reconciliation", "Data lead", "CIO", "finance and payroll owners", "audit"),
    ("Vendor selection and contract", "Commercial lead", "CIO", "legal, security, finance", "programme board"),
    ("Security, access and segregation of duties", "CISO", "CIO", "internal audit", "all users"),
    ("Training and adoption", "Business change lead", "Programme director", "super-users", "line managers"),
    ("Cutover and rollback decision", "Programme director", "CIO", "vendor lead, service owner", "whole organisation"),
    ("Service operation and SLO reporting", "Service owner", "CIO", "vendor support", "users"),
]


VENDOR_CRITERIA = {
    "functional_fit": 25, "implementation_evidence": 20, "data_migration": 15,
    "security_and_access": 15, "whole_life_cost": 15, "exit_and_portability": 10,
}


def score_vendor(name: str, scores: dict, evidence: dict,
                 weights: dict | None = None) -> dict:
    """Weighted vendor score. Every score needs evidence text; nothing is assumed."""
    weights = weights or VENDOR_CRITERIA
    if sum(weights.values()) != 100:
        raise InvalidAssumptionError(f"vendor weights must sum to 100, got {sum(weights.values())}")
    missing = [c for c in weights if c not in scores]
    if missing:
        raise InvalidAssumptionError(f"vendor {name!r} missing scores for {missing}")
    for criterion in weights:
        score = scores[criterion]
        if not isinstance(score, (int, float)) or not 0 <= score <= 5:
            raise InvalidAssumptionError(
                f"vendor {name!r} score for {criterion} must be 0 to 5, got {score!r}")
        if not str(evidence.get(criterion) or "").strip():
            raise InvalidAssumptionError(
                f"vendor {name!r} score for {criterion} has no evidence, scoring refused")
    weighted = sum(scores[c] / 5 * weights[c] for c in weights)
    red_flags = [c for c in weights if scores[c] <= 1]
    return {"vendor": name, "weighted_score_out_of_100": round(weighted, 1),
            "red_flag_criteria": red_flags,
            "recommendation": "exclude or remediate red flags before shortlist" if red_flags
            else "eligible for shortlist subject to reference checks"}


@dataclass
class Slo:
    name: str
    target_percent: float
    window_days: int = 30

    def error_budget_minutes(self) -> float:
        if not 0 < self.target_percent < 100:
            raise InvalidAssumptionError(
                f"SLO target must be between 0 and 100 percent, got {self.target_percent}")
        if self.window_days <= 0:
            raise InvalidAssumptionError(f"SLO window must be positive, got {self.window_days}")
        return round((100 - self.target_percent) / 100 * self.window_days * 24 * 60, 1)


SLOS = [Slo("intelligence run success", 99.0), Slo("live data freshness under 24 hours", 95.0),
        Slo("brief published after successful run", 99.5)]


def burn_rate(consumed_minutes: float, slo: Slo, elapsed_days: float) -> float:
    """Error budget burn: 1.0 means budget spent exactly as fast as time passes."""
    if consumed_minutes < 0 or elapsed_days <= 0:
        raise InvalidAssumptionError("burn inputs must be non-negative minutes and positive days")
    budget = slo.error_budget_minutes()
    expected = budget * min(elapsed_days, slo.window_days) / slo.window_days
    if expected == 0:
        raise InvalidAssumptionError("elapsed window too small to compute burn rate")
    return round(consumed_minutes / expected, 2)


def _money(value: float) -> str:
    return f"GBP {value:,.0f}"


def build_ownership_pack(items: list[Opportunity], stats: dict, provenance: dict) -> tuple[str, dict]:
    tco = tco_model(items)
    risks = Counter(r.split(",")[0] for x in items for r in x.risks)
    domains = Counter(t for x in items for t in x.matched_terms)
    anchor, scenarios = tco["anchor"], tco["scenarios"]
    lines = ["# CIO production ownership pack", "",
      f"Source: {provenance['source']} ({provenance['source_url']})",
      f"Retrieved: {provenance['retrieved_at']} - pages fetched: {provenance['pages_fetched']}",
      f"Live signals: {stats['erp_signals']} from {stats['notices_scanned']} notices scanned. "
      "This pack is a deployment ownership template anchored on live public notices. "
      "It is not a real CIO role, budget approval or vendor commitment.", "",
      "## Total cost of ownership - 5 year whole-life view", "",
      f"Anchor: median published contract value {_money(anchor['median_published_gbp'])} across "
      f"{anchor['signals_with_value']} live signals with a value "
      f"({anchor['signals_without_value']} publish none). Range "
      f"{_money(anchor['min_published_gbp'])} to {_money(anchor['max_published_gbp'])}. "
      "Scenario lines are that median multiplied by labelled planning factors. "
      "Replace every factor with quoted costs before any commitment.", "",
      "| Cost line | Low | Base | High |", "|---|---:|---:|---:|"]
    for name in TCO_FACTORS["base"]:
        lines.append(f"| {name.replace('_', ' ')} | "
                     + " | ".join(_money(scenarios[s]["lines_gbp"][name])
                                  for s in ("low", "base", "high")) + " |")
    lines.append("| **5 year total** | " + " | ".join(
        f"**{_money(scenarios[s]['total_gbp'])}**" for s in ("low", "base", "high")) + " |")
    lines += ["", "Planning factors as multiples of the median published value: "
              + "; ".join(f"{s} total x{scenarios[s]['total_multiple_of_median']:.2f}"
                          for s in ("low", "base", "high")) + ".", "",
      "## Benefits register - measure, do not assume", "",
      "| Benefit | Measure | Owner | Baseline method | Target rule |",
      "|---|---|---|---|---|"]
    lines += [f"| {b} | {m} | {o} | {base} | {rule} |" for b, m, o, base, rule in BENEFITS]
    lines += ["", "No saving percentage is claimed here. Benefits are only real once a baseline "
              "is measured and the same measure moves after go-live.", "",
      "## RACI", "", "| Decision or activity | Responsible | Accountable | Consulted | Informed |",
      "|---|---|---|---|---|"]
    lines += [f"| {a} | {r} | {acc} | {c} | {i} |" for a, r, acc, c, i in RACI]
    lines += ["", "## Vendor scoring - evidence or no score", "",
      "Weights sum to 100. Scores run 0 to 5 and the scoring engine refuses any score "
      "without evidence text. Any criterion scored 1 or below is a red flag that must be "
      "remediated or the vendor excluded before shortlist.", "",
      "| Criterion | Weight | Evidence required |", "|---|---:|---|",
      "| functional fit | 25 | scripted demo against real scenarios, fit-gap log |",
      "| implementation evidence | 20 | two comparable live references, named team CVs |",
      "| data migration | 15 | rehearsal plan, reconciliation method, cutover timing proof |",
      "| security and access | 15 | access model, segregation of duties, penetration test summary |",
      "| whole-life cost | 15 | 5 year priced schedule including exit, indexation capped |",
      "| exit and portability | 10 | data export format tested, exit assistance terms |", "",
      "## Market signals behind this pack", ""]
    lines += [f"- {term}: {count} live signal(s)" for term, count in domains.most_common(8)] \
        or ["- No ERP signal in this window."]
    lines += ["", "## Risk register from live feed evidence", ""]
    lines += [f"- {risk}: {count} signal(s) - owner CIO, review at each gate"
              for risk, count in risks.most_common(8)] or ["- No material feed risk recorded."]
    lines += ["", "## Service levels and error budget", "",
      "| SLO | Target | Window | Error budget |", "|---|---:|---:|---:|"]
    lines += [f"| {s.name} | {s.target_percent}% | {s.window_days} days | "
              f"{s.error_budget_minutes():,.0f} minutes |" for s in SLOS]
    lines += ["", "Burn rate above 1.0 freezes non-essential change until the budget recovers. "
              "Burn rate above 2.0 escalates to the CIO the same day.", "",
      "## Runbook", "",
      "### Daily", "- Check the scheduled run succeeded and the brief retrieval timestamp is under 24 hours old.",
      "- Review new PURSUE signals by human eye before any outreach or commitment.",
      "", "### Incident severities",
      "- Sev 1: wrong figures published or service down. Stop publication, correct, notify CIO within 1 hour.",
      "- Sev 2: live source failing or schema drift. Loud failure is correct behaviour, never publish stale data as live.",
      "- Sev 3: single notice malformed. Log, skip only that record, review pattern weekly.",
      "", "### Go or no-go gates",
      "- Gate 1 qualify: sponsor, budget holder and incumbent contract end confirmed in writing.",
      "- Gate 2 design: fit-gap signed, migration rehearsal reconciled, security model approved.",
      "- Gate 3 cutover: migrated balances agree, payroll parallel run clean, rollback rehearsed, support rota staffed.",
      "- Any gate failing means no-go. A date never overrides a failed gate.",
      "", "### Rollback", "- Keep legacy read-only access and the last reconciled extract until hypercare exit.",
      "- Rollback trigger and decision owner are named before cutover weekend, not during it.", "",
      "## Honest limits", "",
      "- TCO scenarios are planning arithmetic on published values, not quotes, forecasts or approved budgets.",
      "- Public notices show intent and timing, not internal readiness or vendor performance.",
      "- Vendor scoring needs reviewer evidence; this pack deliberately contains no invented vendor scores.", ""]
    summary = {"tco": tco, "slos": [{"name": s.name, "target_percent": s.target_percent,
                                     "window_days": s.window_days,
                                     "error_budget_minutes": s.error_budget_minutes()} for s in SLOS],
               "vendor_criteria_weights": VENDOR_CRITERIA,
               "benefits": [b[0] for b in BENEFITS], "raci_activities": len(RACI)}
    return "\n".join(lines), summary
