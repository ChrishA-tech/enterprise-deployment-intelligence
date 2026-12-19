"""Command line entry point: fetch live, score, write brief and data files."""
from __future__ import annotations
import argparse, csv, json, sys
from pathlib import Path
from .brief import build_brief, build_html
from .ownership import build_ownership_pack
from .client import fetch_releases
from .errors import DeploymentIntelligenceError
from .scoring import analyse

def main(argv=None) -> int:
    parser = argparse.ArgumentParser(description="Live ERP deployment intelligence from UK Contracts Finder")
    parser.add_argument("--days", type=int, default=90)
    parser.add_argument("--max-pages", type=int, default=10)
    parser.add_argument("--out", default="outputs")
    args = parser.parse_args(argv)
    try:
        releases, provenance = fetch_releases(days=args.days, max_pages=args.max_pages)
    except DeploymentIntelligenceError as exc:
        print(f"error [{exc.code}]: {exc}", file=sys.stderr)
        return 2
    items, stats = analyse(releases)
    out = Path(args.out)
    try:
        out.mkdir(parents=True, exist_ok=True)
    except OSError as exc:
        print(f"error [output_unavailable]: cannot create {out}: {exc}", file=sys.stderr)
        return 2
    (out / "cio-brief.md").write_text(build_brief(items, stats, provenance), encoding="utf-8")
    (out / "dashboard.html").write_text(build_html(items, stats, provenance), encoding="utf-8")
    pack, ownership = build_ownership_pack(items, stats, provenance)
    (out / "cio-ownership-pack.md").write_text(pack, encoding="utf-8")
    (out / "summary.json").write_text(json.dumps({"provenance": provenance, "stats": stats,
        "ownership": ownership,
        "opportunities": [x.to_dict() for x in items]}, indent=2), encoding="utf-8")
    with (out / "opportunities.csv").open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=["band", "readiness", "relevance", "buyer", "title", "stage", "value_gbp", "deadline", "matched_terms", "risks"])
        writer.writeheader()
        for x in items:
            writer.writerow({"band": x.band, "readiness": x.readiness, "relevance": x.relevance, "buyer": x.buyer,
                "title": x.title, "stage": x.stage, "value_gbp": x.value_gbp, "deadline": x.deadline,
                "matched_terms": ";".join(x.matched_terms), "risks": "; ".join(x.risks)})
    print(json.dumps({"provenance": provenance, "stats": stats}, indent=2))
    return 0

if __name__ == "__main__":
    raise SystemExit(main())
