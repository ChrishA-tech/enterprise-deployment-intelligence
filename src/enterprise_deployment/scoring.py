"""ERP deployment signal detection and readiness scoring.

Scores are transparent triage aids, not win probabilities. Every point is
traceable to a field present or absent in the live notice.
"""
from __future__ import annotations
import re
from dataclasses import asdict, dataclass, field
from datetime import datetime, timezone

KEYWORDS = {
    "erp": 30, "enterprise resource planning": 35, "sap": 25, "oracle fusion": 25,
    "workday": 25, "microsoft dynamics": 25, "dynamics 365": 25, "netsuite": 22,
    "finance system": 20, "financial management system": 22, "hr system": 18,
    "human resources system": 20, "payroll system": 18, "crm": 15,
    "customer relationship management": 18, "systems integration": 18,
    "system implementation": 20, "software implementation": 18,
    "digital transformation": 12, "legacy system": 14, "data migration": 14,
}

@dataclass
class Opportunity:
    ocid: str
    title: str
    buyer: str
    stage: str
    published: str
    deadline: str
    value_gbp: float | None
    matched_terms: list[str]
    relevance: int
    readiness: int
    band: str
    risks: list[str] = field(default_factory=list)
    strengths: list[str] = field(default_factory=list)
    source_url: str = ""
    def to_dict(self): return asdict(self)

def _parse_dt(value):
    if not value: return None
    try: return datetime.fromisoformat(str(value).replace("Z", "+00:00"))
    except ValueError: return None

def _text(release: dict) -> str:
    tender = release.get("tender") or {}
    parts = [tender.get("title", ""), tender.get("description", "")]
    for item in tender.get("items") or []:
        parts += [item.get("description", ""), (item.get("classification") or {}).get("description", "")]
    return " ".join(str(p) for p in parts).lower()

def score_release(release: dict, now: datetime | None = None) -> Opportunity | None:
    now = now or datetime.now(timezone.utc)
    tender = release.get("tender") or {}
    text = _text(release)
    matched = [term for term in KEYWORDS if re.search(r"(?<![a-z0-9])" + re.escape(term) + r"(?![a-z0-9])", text)]
    if not matched:
        return None
    relevance = min(100, sum(KEYWORDS[t] for t in matched))
    strong = {"erp", "enterprise resource planning", "finance system", "financial management system",
              "hr system", "human resources system", "payroll system", "crm",
              "customer relationship management", "system implementation", "software implementation"}
    context = ("implement", "deployment", "deploy", "platform", "migration", "integration",
               "replacement", "replace", "transformation", "procurement of", "supply and")
    if not (set(matched) & strong) and not any(word in text for word in context):
        return None
    if relevance < 18:
        return None
    tags = release.get("tag") or []
    stage = tags[0] if tags else "unknown"
    buyer = ((release.get("buyer") or {}).get("name") or "Not stated")
    value = ((tender.get("value") or {}).get("amount"))
    value = float(value) if isinstance(value, (int, float)) else None
    deadline_raw = ((tender.get("tenderPeriod") or {}).get("endDate") or "")
    deadline = _parse_dt(deadline_raw)
    documents = tender.get("documents") or []
    lots = tender.get("lots") or []
    criteria = tender.get("awardCriteria") or tender.get("awardCriteriaDetails") or ""
    description = str(tender.get("description") or "")
    score, risks, strengths = 35, [], []
    if stage == "tender": score += 20; strengths.append("live tender stage")
    elif stage == "planning": score += 12; strengths.append("early planning signal")
    elif stage == "award": score -= 15; risks.append("already awarded, use for market learning not pursuit")
    if value is not None: score += 12; strengths.append("published value")
    else: risks.append("no published value, budget readiness unknown")
    if documents: score += 10; strengths.append(f"{len(documents)} tender document(s) linked")
    else: risks.append("no documents in feed, requirements unverified")
    if lots: score += 5; strengths.append(f"{len(lots)} lot(s) defined")
    if criteria: score += 6; strengths.append("award criteria present")
    else: risks.append("award criteria absent from feed")
    if len(description) >= 500: score += 7; strengths.append("detailed scope description")
    elif len(description) < 120: risks.append("thin scope description")
    if deadline:
        runway = (deadline - now).days
        if runway >= 30: score += 10; strengths.append(f"{runway} days to deadline")
        elif runway >= 14: score += 5; strengths.append(f"{runway} days to deadline")
        elif runway >= 0: score -= 10; risks.append(f"only {runway} days to deadline")
        else: score -= 20; risks.append("deadline already passed")
    elif stage == "tender":
        risks.append("tender deadline missing from feed")
    if value is not None and value >= 10_000_000:
        risks.append("large programme value, delivery and governance scrutiny likely high")
    score = max(0, min(100, score))
    band = "PURSUE" if score >= 70 and stage != "award" else "QUALIFY" if score >= 50 and stage != "award" else "WATCH"
    ocid = str(release.get("ocid") or "")
    return Opportunity(ocid=ocid, title=str(tender.get("title") or "Untitled notice"), buyer=str(buyer),
        stage=str(stage), published=str(release.get("date") or ""), deadline=str(deadline_raw or ""),
        value_gbp=value, matched_terms=sorted(matched), relevance=relevance, readiness=score, band=band,
        risks=risks, strengths=strengths,
        source_url=f"https://www.contractsfinder.service.gov.uk/Notice/{ocid}" if ocid else "")

def analyse(releases: list[dict], now: datetime | None = None) -> tuple[list[Opportunity], dict]:
    seen, duplicates, scored = set(), 0, []
    for release in releases:
        ocid = str(release.get("ocid") or "")
        if ocid and ocid in seen:
            duplicates += 1
            continue
        seen.add(ocid)
        item = score_release(release, now=now)
        if item: scored.append(item)
    scored.sort(key=lambda x: (x.readiness, x.relevance), reverse=True)
    stats = {"notices_scanned": len(releases), "duplicate_ocids_skipped": duplicates,
             "erp_signals": len(scored),
             "pursue": sum(1 for x in scored if x.band == "PURSUE"),
             "qualify": sum(1 for x in scored if x.band == "QUALIFY"),
             "watch": sum(1 for x in scored if x.band == "WATCH"),
             "missing_value": sum(1 for x in scored if x.value_gbp is None),
             "awarded": sum(1 for x in scored if x.stage == "award")}
    return scored, stats
