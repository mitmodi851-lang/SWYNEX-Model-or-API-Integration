"""CLI for the Customer Feedback Analyzer.

Usage:
  python main.py --text "The app crashes when I upload a photo"
  python main.py --file examples/sample_input.txt --output examples/sample_output.json
  python main.py --file examples/sample_input.txt --mock     # no API key needed
"""
import argparse
import json
import sys

from analyzer import analyze_feedback, analyze_mock, get_client


def main() -> int:
    p = argparse.ArgumentParser(description="Analyze customer feedback with the Claude API")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--text", help="A single piece of feedback")
    src.add_argument("--file", help="Text file with one feedback item per line")
    p.add_argument("--output", help="Write results to this JSON file")
    p.add_argument("--mock", action="store_true", help="Use offline mock instead of the API")
    args = p.parse_args()

    if args.text:
        items = [args.text]
    else:
        with open(args.file, encoding="utf-8") as f:
            items = [line.strip() for line in f if line.strip()]

    client = None if args.mock else get_client()
    results = []
    for text in items:
        try:
            analysis = analyze_mock(text) if args.mock else analyze_feedback(text, client=client)
        except Exception as e:  # keep going if one item fails
            analysis = {"error": str(e)}
        results.append({"input": text, "analysis": analysis})

    out = json.dumps(results, indent=2, ensure_ascii=False)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(out)
        print(f"Saved {len(results)} result(s) to {args.output}")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    sys.exit(main())
