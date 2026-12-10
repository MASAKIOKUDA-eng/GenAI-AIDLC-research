#!/usr/bin/env python3
"""AI-DLC の判断（指示、質問、承認、差し戻しなど）を decisions.jsonl に1行追記する。

使い方：
  python3 -I scripts/aidlc_log.py --type approval --actor human --phase inception \
      --gate G1 --summary "要件を承認" [--intent <ID>] [--commit <SHA>]

  python3 -I scripts/aidlc_log.py --set-intent <ID>   # 作業中の intent を切り替える

秘密情報（アクセスキー、アカウント ID、メールアドレスなど）らしき値が入っていると、
書き込まずに終了コード 2 で止まる。
"""

from __future__ import annotations

import argparse
import json
import re
import sys
from pathlib import Path

# python3 -I ではスクリプトのフォルダが import の対象にならないため、明示的に足す
sys.path.insert(0, str(Path(__file__).resolve().parent))

from aidlc_common import (
    CURRENT_INTENT_FILE,
    DECISIONS_LOG,
    INTENT_ID_RE,
    current_intent,
    find_secrets,
    now_iso,
    append_jsonl,
)  # noqa: E402

PHASES = ["inception", "construction", "operations"]
TYPES = ["instruction", "question", "answer", "decision", "approval", "rejection", "report", "change"]
ACTORS = ["human", "ai"]
GATES = ["G1", "G2", "G3", "G4"]
COMMIT_RE = re.compile(r"^[0-9a-f]{7,40}$")


def parse_args(argv: list[str]) -> argparse.Namespace:
    p = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    p.add_argument("--set-intent", metavar="ID", help="作業中の intent を切り替えて終わる")
    p.add_argument("--intent", help="省略時は aidlc/current-intent の値")
    p.add_argument("--phase", choices=PHASES)
    p.add_argument("--type", choices=TYPES)
    p.add_argument("--actor", choices=ACTORS)
    p.add_argument("--gate", choices=GATES)
    p.add_argument("--summary", help="要旨（200字以内）")
    p.add_argument("--commit", help="関係するコミットの SHA")
    args = p.parse_args(argv)
    if not args.set_intent:
        missing = [n for n in ("phase", "type", "actor", "summary") if getattr(args, n) is None]
        if missing:
            p.error("必須：" + ", ".join("--" + m for m in missing))
    return args


def main(argv: list[str]) -> int:
    args = parse_args(argv)

    if args.set_intent:
        if not INTENT_ID_RE.match(args.set_intent):
            print("intent の ID は小文字英数字・ハイフン・アンダースコアの3〜64字にしてください", file=sys.stderr)
            return 2
        CURRENT_INTENT_FILE.write_text(args.set_intent + "\n", encoding="utf-8")
        print(f"作業中の intent：{args.set_intent}")
        return 0

    intent = args.intent or current_intent()
    if not INTENT_ID_RE.match(intent):
        print("intent の ID が不正です", file=sys.stderr)
        return 2
    summary = " ".join(args.summary.split())
    if not 1 <= len(summary) <= 200:
        print("--summary は1〜200字にしてください", file=sys.stderr)
        return 2
    if args.commit and not COMMIT_RE.match(args.commit):
        print("--commit はコミットの SHA（16進数7〜40字）にしてください", file=sys.stderr)
        return 2
    if args.type in ("approval", "rejection") and not args.gate:
        print("承認・差し戻しには --gate を付けてください", file=sys.stderr)
        return 2
    if args.type == "approval" and args.actor != "human":
        print("承認できるのは人だけです（--actor human）", file=sys.stderr)
        return 2
    hits = find_secrets(summary)
    if hits:
        print("秘密情報らしき値が含まれているため記録しません。伏せてから再実行してください", file=sys.stderr)
        return 2

    record = {
        "ts": now_iso(),
        "intent": intent,
        "phase": args.phase,
        "type": args.type,
        "actor": args.actor,
        "gate": args.gate,
        "summary": summary,
        "commit": args.commit,
    }
    append_jsonl(DECISIONS_LOG, json.dumps({k: v for k, v in record.items() if v is not None}, ensure_ascii=False))
    print(f"記録しました：{intent} {args.phase} {args.type}")
    return 0


if __name__ == "__main__":
    sys.exit(main(sys.argv[1:]))
