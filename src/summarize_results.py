from __future__ import annotations

import argparse
import json
from pathlib import Path

from evaluate_fig1 import make_scatter, summarize, write_markdown


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("json_path")
    parser.add_argument("--md-path")
    parser.add_argument("--fig-path")
    args = parser.parse_args()

    payload = json.loads(Path(args.json_path).read_text(encoding="utf-8"))
    rows = payload["rows"]
    payload["summary"] = summarize(rows)
    base = Path(args.json_path).with_suffix("")
    md_path = Path(args.md_path) if args.md_path else base.with_suffix(".md")
    fig_path = Path(args.fig_path) if args.fig_path else base.with_name(base.name + "_scatter.png")
    write_markdown(payload, md_path)
    make_scatter(rows, fig_path)
    print(f"Wrote {md_path}")
    print(f"Wrote {fig_path}")


if __name__ == "__main__":
    main()
