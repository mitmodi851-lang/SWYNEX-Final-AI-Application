"""CLI: python main.py --text "..." | --file examples/sample_input.txt  [--mock] [--prompt v1|v2] [--no-redact] [--output out.json]"""
import argparse
import json

from analyzer import analyze_safe, get_client, FeedbackError


def main() -> int:
    p = argparse.ArgumentParser(description="Customer feedback analyzer (Claude API)")
    src = p.add_mutually_exclusive_group(required=True)
    src.add_argument("--text")
    src.add_argument("--file", help="One feedback item per line")
    p.add_argument("--output")
    p.add_argument("--mock", action="store_true", help="Offline heuristic, no API key")
    p.add_argument("--prompt", default="v2", choices=["v1", "v2"])
    p.add_argument("--no-redact", action="store_true", help="Do NOT mask emails/numbers before sending")
    args = p.parse_args()

    if args.text is not None:
        items = [args.text]
    else:
        with open(args.file, encoding="utf-8") as f:
            items = [line.strip() for line in f if line.strip()]

    client = None
    if not args.mock:
        try:
            client = get_client()
        except FeedbackError as e:
            print(f"Error: {e}")
            return 1

    results = [{"input": t, "result": analyze_safe(t, client=client, mock=args.mock, prompt_version=args.prompt,
                                       redact=not args.no_redact)}
               for t in items]
    out = json.dumps(results, indent=2, ensure_ascii=False)
    if args.output:
        with open(args.output, "w", encoding="utf-8") as f:
            f.write(out)
        print(f"Saved {len(results)} result(s) to {args.output}")
    else:
        print(out)
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
