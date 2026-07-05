"""CLI — `rag-eval run --data data/qa.json` scores the pipeline and prints the report."""
from __future__ import annotations

import argparse
import sys
from pathlib import Path

from .dataset import load_corpus, load_dataset, validate_item
from .pipeline import MockRAG
from .report import build_report, evaluate, to_markdown


def main(argv=None) -> int:
    try:
        sys.stdout.reconfigure(encoding="utf-8")  # Windows cp1252 vs box/emoji chars
    except Exception:
        pass

    p = argparse.ArgumentParser(prog="rag-eval", description="RAG evaluation harness.")
    sub = p.add_subparsers(dest="cmd", required=True)

    r = sub.add_parser("run", help="score the RAG pipeline and render a markdown report")
    r.add_argument("--data", default="data/qa.json")
    r.add_argument("--corpus", default="data/corpus.json")
    r.add_argument("--k", type=int, default=3)
    r.add_argument("--out", default=None, help="write the report here instead of stdout")

    args = p.parse_args(argv)

    if args.cmd == "run":
        corpus = load_corpus(args.corpus)
        items = load_dataset(args.data)
        problems = {it.id: errs for it in items if (errs := validate_item(it, corpus))}
        if problems:
            for iid, errs in problems.items():
                print(f"invalid item {iid}: {'; '.join(errs)}")
            return 2

        rows = evaluate(items, corpus, MockRAG(corpus, k=args.k), k=args.k)
        report = build_report(rows)
        md = to_markdown(rows, report)
        if args.out:
            Path(args.out).write_text(md, encoding="utf-8")
            print(f"wrote {args.out}")
        else:
            print(md)
        return 0

    return 1


if __name__ == "__main__":
    raise SystemExit(main())
