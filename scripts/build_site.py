#!/usr/bin/env python3
"""Write site/data.js from the sample answers and the real scorer. Run from the repo root."""
import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[1]


def main():
    run = subprocess.run(
        [sys.executable, "scripts/score_answers.py", "examples/answers", "--brand", "assets/brand.example.json", "--json"],
        cwd=ROOT, check=True, capture_output=True, text=True, encoding="utf-8",
    )
    answers = []
    for path in sorted((ROOT / "examples" / "answers").glob("*.md")):
        head, body = path.read_text(encoding="utf-8").split("\n\n", 1)
        meta = dict(line.split(": ", 1) for line in head.splitlines())
        answers.append({"question": meta["question"], "run": meta["run"], "text": body.strip()})
    data = {
        "score": json.loads(run.stdout),
        "brand": json.loads((ROOT / "assets" / "brand.example.json").read_text(encoding="utf-8")),
        "answers": answers,
    }
    out = ROOT / "site" / "data.js"
    out.write_text("window.AUDIT = " + json.dumps(data, ensure_ascii=False, indent=1) + ";\n", encoding="utf-8")
    print("wrote", out.relative_to(ROOT))


if __name__ == "__main__":
    main()
