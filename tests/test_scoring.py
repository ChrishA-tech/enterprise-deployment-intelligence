# Test-only fixtures shaped like OCDS releases. They are never project data.
from datetime import datetime, timezone
from enterprise_deployment.scoring import analyse, score_release
NOW = datetime(2026, 12, 19, tzinfo=timezone.utc)
def release(**over):
    base = {"ocid": "ocds-test-1", "date": "2026-12-18T09:00:00Z", "tag": ["tender"],
      "buyer": {"name": "Example Council"},
      "tender": {"title": "ERP finance system implementation", "description": "x" * 600,
        "value": {"amount": 2_000_000}, "tenderPeriod": {"endDate": "2027-02-01T12:00:00Z"},
        "documents": [{"id": "1"}], "lots": [{"id": "1"}], "awardCriteria": "quality"}}
    base.update(over); return base
def test_strong_tender_scores_pursue():
    item = score_release(release(), now=NOW)
    assert item.band == "PURSUE" and item.readiness >= 70 and "erp" in item.matched_terms
def test_irrelevant_notice_ignored():
    r = release(); r["tender"] = {"title": "Office cleaning", "description": "cleaning"}
    assert score_release(r, now=NOW) is None
def test_award_is_watch_with_risk():
    item = score_release(release(tag=["award"]), now=NOW)
    assert item.band == "WATCH" and any("awarded" in r for r in item.risks)
def test_missing_value_and_short_runway_flagged():
    r = release(); r["tender"]["value"] = {}; r["tender"]["tenderPeriod"] = {"endDate": "2026-12-25T12:00:00Z"}
    item = score_release(r, now=NOW)
    assert item.value_gbp is None and any("no published value" in x for x in item.risks)
    assert any("only 6 days" in x for x in item.risks)
def test_duplicates_skipped_and_stats():
    items, stats = analyse([release(), release()], now=NOW)
    assert len(items) == 1 and stats["duplicate_ocids_skipped"] == 1

def test_vendor_mention_without_deployment_context_ignored():
    r = release(); r["tender"] = {"title": "Employee engagement survey", "description": "Survey results loaded into Workday for reporting."}
    assert score_release(r, now=NOW) is None
