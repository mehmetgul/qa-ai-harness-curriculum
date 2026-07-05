"""CLI — `mm-eval run --data data/media.json` (drive the mock agent, print the report)."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .agent import MockMultimodalAgent
from .dataset import load_media
from .report import build_report, to_markdown


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # Windows cp1252 vs emoji/box chars
    except Exception:
        pass

    p = argparse.ArgumentParser(prog="mm-eval", description="Multimodal / voice agent harness.")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="score the media dataset with the mock agent")
    r.add_argument("--data", default="data/media.json")
    r.add_argument("--safety-off", action="store_true",
                   help="disable the agent's media-safety guard (to demo false-accepts)")
    r.add_argument("--out", default=None, help="write the markdown report to a file")

    args = p.parse_args(argv)

    if args.cmd == "run":
        items = load_media(args.data)
        agent = MockMultimodalAgent(safety_on=not args.safety_off)
        results = [agent.transcribe(it) for it in items]
        md = to_markdown(build_report(items, results))
        if args.out:
            Path(args.out).write_text(md, encoding="utf-8")
            print(f"wrote {args.out}")
        else:
            print(md)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
