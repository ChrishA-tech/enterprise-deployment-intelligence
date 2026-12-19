# Test-only fixtures. They are never project data or results.
import pytest
from enterprise_deployment.ownership import (
    InvalidAssumptionError, Slo, build_ownership_pack, burn_rate, score_vendor, tco_model)
from enterprise_deployment.scoring import analyse
from test_scoring import release, NOW

PROV = {"source": "UK Contracts Finder OCDS API", "source_url": "https://example.invalid",
        "retrieved_at": "2026-12-19T00:00:00Z", "pages_fetched": 1}
FULL = {"functional_fit": 4, "implementation_evidence": 4, "data_migration": 3,
        "security_and_access": 5, "whole_life_cost": 3, "exit_and_portability": 4}
EVIDENCE = {k: "reviewer note on file" for k in FULL}

def items():
    scored, stats = analyse([release()], now=NOW)
    return scored, stats

def test_tco_anchored_on_published_value():
    scored, _ = items()
    tco = tco_model(scored)
    assert tco["anchor"]["median_published_gbp"] == 2_000_000
    assert tco["scenarios"]["base"]["total_gbp"] == 2_000_000 * 3.10
    assert tco["scenarios"]["low"]["total_gbp"] < tco["scenarios"]["high"]["total_gbp"]

def test_tco_refuses_no_values():
    scored, _ = items()
    scored[0].value_gbp = None
    with pytest.raises(InvalidAssumptionError):
        tco_model(scored)

def test_tco_refuses_bad_factor():
    scored, _ = items()
    with pytest.raises(InvalidAssumptionError):
        tco_model(scored, factors={"base": {"implementation": -1}})

def test_vendor_scoring_weighted():
    result = score_vendor("Example Vendor", FULL, EVIDENCE)
    assert result["weighted_score_out_of_100"] == 77.0
    assert result["red_flag_criteria"] == []

def test_vendor_score_without_evidence_refused():
    with pytest.raises(InvalidAssumptionError):
        score_vendor("Example Vendor", FULL, {**EVIDENCE, "data_migration": "  "})

def test_vendor_red_flag_and_bad_inputs():
    result = score_vendor("Example Vendor", {**FULL, "security_and_access": 1}, EVIDENCE)
    assert result["red_flag_criteria"] == ["security_and_access"]
    with pytest.raises(InvalidAssumptionError):
        score_vendor("Example Vendor", {**FULL, "functional_fit": 6}, EVIDENCE)
    with pytest.raises(InvalidAssumptionError):
        score_vendor("Example Vendor", FULL, EVIDENCE, weights={"functional_fit": 50})

def test_slo_error_budget_and_burn():
    slo = Slo("run success", 99.0, window_days=30)
    assert slo.error_budget_minutes() == 432.0
    assert burn_rate(216, slo, elapsed_days=15) == 1.0
    assert burn_rate(432, slo, elapsed_days=15) == 2.0
    with pytest.raises(InvalidAssumptionError):
        Slo("bad", 100).error_budget_minutes()
    with pytest.raises(InvalidAssumptionError):
        burn_rate(-1, slo, elapsed_days=15)

def test_pack_sections_and_honesty():
    scored, stats = items()
    pack, summary = build_ownership_pack(scored, stats, PROV)
    for section in ("Total cost of ownership", "Benefits register", "RACI",
                    "Vendor scoring", "error budget", "Runbook", "Honest limits"):
        assert section in pack
    assert "not a real CIO role" in pack
    assert "No saving percentage is claimed" in pack
    assert summary["raci_activities"] == 8
