import io, json
import pytest
from enterprise_deployment.brief import build_brief
from enterprise_deployment.client import build_url, fetch_page
from enterprise_deployment.errors import InvalidWindowError, SchemaDriftError
from enterprise_deployment.scoring import analyse
from test_scoring import release, NOW
class Response(io.BytesIO):
    def __enter__(self): return self
    def __exit__(self, *args): self.close()
def test_invalid_window_rejected():
    with pytest.raises(InvalidWindowError): build_url(days=0)
def test_schema_drift_is_loud():
    opener = lambda req, timeout: Response(json.dumps({"nope": []}).encode())
    with pytest.raises(SchemaDriftError):
        fetch_page("https://www.contractsfinder.service.gov.uk/x", opener=opener)
def test_unexpected_host_refused():
    with pytest.raises(SchemaDriftError): fetch_page("https://example.com/x")
def test_brief_has_30_60_90_and_provenance():
    items, stats = analyse([release()], now=NOW)
    brief = build_brief(items, stats, {"source": "UK Contracts Finder OCDS API", "source_url": "https://example.invalid", "retrieved_at": "2026-12-19T00:00:00Z", "pages_fetched": 1})
    assert "30-60-90" in brief and "not win probabilities" in brief and "Example Council" in brief

def test_non_object_release_is_schema_drift():
    opener = lambda req, timeout: Response(json.dumps({"releases": ["bad"]}).encode())
    with pytest.raises(SchemaDriftError):
        fetch_page("https://www.contractsfinder.service.gov.uk/x", opener=opener)
def test_invalid_timeout_rejected():
    with pytest.raises(InvalidWindowError):
        fetch_page("https://www.contractsfinder.service.gov.uk/x", timeout=0)
