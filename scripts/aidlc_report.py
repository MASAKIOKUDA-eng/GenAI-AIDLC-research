#!/usr/bin/env python3
"""AI-DLC のログを集計し、Markdown の表を出す。

使い方：
  python3 -I scripts/aidlc_report.py                 # すべての intent
  python3 -I scripts/aidlc_report.py --intent <ID>   # 1つの intent だけ

集計すること：
  - フェーズごとの所要時間（そのフェーズの最初と最後の記録の差）と判断の件数
  - ゲートごとの承認・差し戻しの回数
  - 人の関与（指示、回答、承認、差し戻し、プロンプトの送信）と AI からの質問の回数
  - AI が使ったツール、触ったファイル、実行したプログラムの回数
"""

from __future__ import annotations

import argparse
import json
import sys
from collections import Counter, defaultdict
from datetime import datetime
from pathlib import Path

# python3 -I ではスクリプトのフォルダが import の対象にならないため、明示的に足す
sys.path.insert(0, str(Path(__file__).resolve().parent))

from aidlc_common import DECISIONS_LOG, TOOL_LOG_DIR  # noqa: E402

PHASES = ["inception", "construction", "operations"]


def read_jsonl(paths: list[Path]) -> list[dict]:
    rows: list[dict] = []
    for path in paths:
        try:
            lines = path.read_text(encoding="utf-8").splitlines()
        except OSError:
            continue
        for n, line in enumerate(lines, 1):
            if not line.strip():
                continue
            try:
                row = json.loads(line)
            except json.JSONDecodeError:
                print(f"読めない行を飛ばしました：{path.name}:{n}", file=sys.stderr)
                continue
            if isinstance(row, dict) and isinstance(row.get("ts"), str):
                rows.append(row)
    return sorted(rows, key=lambda r: r["ts"])


def minutes(rows: list[dict]) -> str:
    if len(rows) < 2:
        return "-"
    start = datetime.fromisoformat(rows[0]["ts"])
    end = datetime.fromisoformat(rows[-1]["ts"])
    return f"{(end - start).total_seconds() / 60:.0f}分"


def table(headers: list[str], rows: list[list[object]]) -> str:
    out = ["| " + " | ".join(headers) + " |", "|" + "---|" * len(headers)]
    out += ["| " + " | ".join(str(c) for c in r) + " |" for r in rows]
    return "\n".join(out)


def report(intent: str, decisions: list[dict], tools: list[dict]) -> str:
    parts = [f"## {intent}"]

    by_phase = defaultdict(list)
    for d in decisions:
        by_phase[d.get("phase")].append(d)
    parts.append("### フェーズ別")
    parts.append(table(
        ["フェーズ", "所要時間", "判断の件数"],
        [[p, minutes(by_phase[p]), len(by_phase[p])] for p in PHASES],
    ))

    gates = defaultdict(Counter)
    for d in decisions:
        if d.get("gate") and d.get("type") in ("approval", "rejection"):
            gates[d["gate"]][d["type"]] += 1
    parts.append("### ゲート")
    parts.append(table(
        ["ゲート", "承認", "差し戻し"],
        [[g, gates[g]["approval"], gates[g]["rejection"]] for g in ("G1", "G2", "G3", "G4")],
    ))

    human = Counter(d["type"] for d in decisions if d.get("actor") == "human")
    ai_questions = sum(1 for d in decisions if d.get("actor") == "ai" and d.get("type") == "question")
    prompts = sum(1 for t in tools if t.get("event") == "UserPromptSubmit")
    parts.append("### 人と AI のやり取り")
    parts.append(table(["項目", "回数"], [
        ["人の指示", human["instruction"]],
        ["人の回答", human["answer"]],
        ["人の承認", human["approval"]],
        ["人の差し戻し", human["rejection"]],
        ["プロンプトの送信", prompts],
        ["AI からの質問", ai_questions],
    ]))

    tool_rows = [t for t in tools if t.get("tool")]
    parts.append("### AI の操作")
    parts.append(table(["ツール", "回数", "失敗"], [
        [name, n, sum(1 for t in tool_rows if t.get("tool") == name and t.get("success") is False)]
        for name, n in Counter(t["tool"] for t in tool_rows).most_common()
    ]) if tool_rows else "記録なし")

    files = Counter(t["path"] for t in tool_rows if t.get("path") and t.get("tool") in ("Edit", "Write", "NotebookEdit"))
    if files:
        parts.append("#### 変更したファイル")
        parts.append(table(["ファイル", "回数"], [[f"`{p}`", n] for p, n in files.most_common(20)]))

    programs = Counter(p for t in tool_rows for p in t.get("programs", []))
    if programs:
        parts.append("#### 実行したプログラム")
        parts.append(table(["プログラム", "回数"], [[f"`{p}`", n] for p, n in programs.most_common(20)]))

    return "\n\n".join(parts)


def main(argv: list[str]) -> int:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--intent")
    args = p.parse_args(argv)

    decisions = read_jsonl([DECISIONS_LOG])
    tools = read_jsonl(sorted(TOOL_LOG_DIR.glob("*.jsonl")))
    intents = sorted({r.get("intent", "unassigned") for r in decisions + tools})
    if args.intent:
        intents = [args.intent]
    if not intents:
        print("記録がありません")
        return 0

    print("# AI-DLC の集計\n")
    for intent in intents:
        print(report(
            intent,
            [d for d in decisions if d.get("intent") == intent],
            [t for t in tools if t.get("intent") == intent],
        ))
        print()
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
