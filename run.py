#!/usr/bin/env python3
import argparse
from pathlib import Path

from claim_drift import analyze_drift, render_markdown


def main() -> int:
    parser = argparse.ArgumentParser(description="Review claim drift between two Markdown/text drafts.")
    parser.add_argument("before", help="Earlier Markdown/text draft.")
    parser.add_argument("after", help="Later Markdown/text draft.")
    parser.add_argument("--evidence", default="", help="Optional structured evidence or change notes file.")
    parser.add_argument("--output", default="claim_drift_review.md", help="Markdown review output path.")
    parser.add_argument("--review-only", action="store_true", help="Accepted for symmetry; output is always review-only.")
    args = parser.parse_args()

    before_text = Path(args.before).read_text(encoding="utf-8")
    after_text = Path(args.after).read_text(encoding="utf-8")
    evidence_text = Path(args.evidence).read_text(encoding="utf-8") if args.evidence else ""

    review = analyze_drift(before_text, after_text, evidence_text)
    output_path = Path(args.output)
    output_path.parent.mkdir(parents=True, exist_ok=True)
    output_path.write_text(render_markdown(review), encoding="utf-8")

    print(f"Wrote {output_path}")
    print(f"Reviewed {len(review['drifts'])} changed claim(s)")
    print("Review-only mode: no source rewrite generated")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
