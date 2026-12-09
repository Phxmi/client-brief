"""Run the morning-brief pipeline and print a readable summary.

Usage: python -m backend.run_pipeline
"""
import json
import sys

from backend.pipeline import config
from backend.pipeline.run import run


def show_item(item: dict) -> None:
    print(f"  [{item['risk'].upper():6}] {item['headline']}")
    print(
        f"           {item['sentiment']}, {item['trajectory']} | {item['lead_source']} "
        f"{item['lead_time'][11:16]} +{item['more_sources']} more | articles {item['article_ids']}"
    )


def main() -> None:
    brief = run()
    config.OUTPUT_DIR.mkdir(parents=True, exist_ok=True)
    out = config.OUTPUT_DIR / "brief.json"
    out.write_text(json.dumps(brief, indent=2, ensure_ascii=False))

    print(f"\nMORNING BRIEF - {brief['client']} - as of {brief['as_of']} ({brief['model']})")
    print(brief["stats"])

    top = brief["top_alert"]
    print("\n== TOP ALERT ==")
    if top is None:
        print("Nothing needs attention today.")
    else:
        show_item(top)
        print(f"\n  Summary: {top['summary']}")
        print(f"  Why: {top['risk_rationale']}")
        print(f"  Confirmed: {top['confirmed_facts']}")
        print(f"  Unverified: {top['unverified_claims']}")
        print(f"  Contradictions: {top['contradictions']}")
        print(f"  Action: {top['recommended_action']}")
        print(f"  Review needed: {top['needs_human_review']}")
        if top.get("draft"):
            print(f"\n  DRAFT STATEMENT:\n  {top['draft']['statement']}")
            for c in top["draft"]["claims"]:
                print(f"    - [{c['status']}] {c['text']} {c['source_doc_ids']}")
            print(f"  Avoid saying: {top['draft']['avoid_saying']}")

    print("\n== OTHER NEWS ==")
    for item in brief["other_news"]:
        show_item(item)

    print("\n== FILTERED OUT (not about the client) ==")
    for f in brief["filtered_out"]:
        print(f"  {f['article_ids']} {f['headline']} -> {f['reason']}")

    u = brief["usage"]
    print(f"\n== COST ({u['model']}) ==")
    if not u["price_known"]:
        print("  No pricing configured for this model: add it to PRICING_PER_MTOK in config.py. Showing tokens only.")
    for stage, s in {**u["by_stage"], "TOTAL": u["total"]}.items():
        print(
            f"  {stage:18} calls {s['calls']:3} (cached {s['cached_calls']:3}) "
            f"in {s['input_tokens']:7} out {s['output_tokens']:6}  ${s['cost_usd']:.4f}"
        )
    print(f"  Billed this run: ${u['billed_this_run_usd']:.4f}")
    if u["calls_without_usage"]:
        print(
            f"  {u['calls_without_usage']} cached calls have no recorded usage (cached before tracking), "
            "so the total is understated. Delete data/cache to get a full figure."
        )
    print(f"\nFull output: {out}")


if __name__ == "__main__":
    sys.exit(main())
