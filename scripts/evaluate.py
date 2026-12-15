import argparse
import json
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(ROOT))
from app.search import search


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("manifest", type=Path)
    parser.add_argument("--k", type=int, default=5)
    args = parser.parse_args()
    cases = []
    if args.k < 1:
        raise ValueError("K must be positive")
    for line in args.manifest.read_text(encoding="utf-8").splitlines():
        case = json.loads(line)
        relevant = set(case["relevant_ids"])
        if not relevant:
            raise ValueError("Every query needs at least one relevant image")
        results = search(case["query"], args.k)["items"]
        ids = [r["id"] for r in results]
        hits = [i + 1 for i, identifier in enumerate(ids) if identifier in relevant]
        cases.append(
            {
                "query": case["query"],
                "recall": len(set(ids) & relevant) / len(relevant),
                "reciprocal_rank": 1 / min(hits) if hits else 0,
                "results": results,
            }
        )
    if not cases:
        raise ValueError("Manifest is empty")
    report = {
        "k": args.k,
        "query_count": len(cases),
        "recall_at_k": sum(c["recall"] for c in cases) / len(cases),
        "mrr_at_k": sum(c["reciprocal_rank"] for c in cases) / len(cases),
        "cases": cases,
        "note": "Interpret together with dataset provenance. Synthetic development queries are not an independent real-image benchmark.",
    }
    (ROOT / "reports/retrieval.json").write_text(
        json.dumps(report, indent=2), encoding="utf-8"
    )
    print(json.dumps({k: v for k, v in report.items() if k != "cases"}, indent=2))


if __name__ == "__main__":
    main()
