#!/usr/bin/env python3
"""Claude Code のフックから呼ばれ、AI の操作をメタデータだけ記録する。

記録するもの：時刻、イベント名、ツール名、リポジトリ内のファイルの相対パス、
Bash で実行したプログラム名（引数は記録しない）、成否、作業中の intent。
記録しないもの：プロンプトの本文、コマンドの引数、ファイルの中身、ツールの出力。

フックの失敗で作業を止めないよう、どんな場合も終了コード 0 で終わる。
"""

from __future__ import annotations

import hashlib
import json
import re
import shlex
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

from aidlc_common import TOOL_LOG_DIR, append_jsonl, current_intent, find_secrets, now_iso  # noqa: E402

PROGRAM_RE = re.compile(r"^[A-Za-z0-9._+-]{1,40}$")
MAX_INPUT_BYTES = 1_000_000


def relative_path(value: object) -> str | None:
    """リポジトリ内のパスだけを相対パスで返す。外のパスは "<outside>"。"""
    if not isinstance(value, str) or not value:
        return None
    try:
        path = Path(value)
        if not path.is_absolute():
            path = ROOT / path
        rel = path.resolve().relative_to(ROOT)
    except (ValueError, OSError):
        return "<outside>"
    text = rel.as_posix()
    return "<masked>" if find_secrets(text) else text


def program_names(command: object) -> list[str]:
    """コマンド文字列から、実行したプログラム名だけを取り出す。"""
    if not isinstance(command, str):
        return []
    names: list[str] = []
    for segment in re.split(r"&&|\|\||[;|\n]", command):
        try:
            tokens = shlex.split(segment)
        except ValueError:
            tokens = segment.split()
        # 先頭の環境変数の代入（値に秘密が入りうる）は飛ばす
        tokens = [t for t in tokens if "=" not in t or t.startswith("-")]
        if not tokens:
            continue
        name = Path(tokens[0]).name
        names.append(name if PROGRAM_RE.match(name) else "<other>")
    return names[:10]


def build_record(event: dict) -> dict:
    session = str(event.get("session_id", ""))
    record = {
        "ts": now_iso(),
        "intent": current_intent(),
        "session": hashlib.sha256(session.encode()).hexdigest()[:12] if session else None,
        "event": event.get("hook_event_name"),
    }
    tool = event.get("tool_name")
    if isinstance(tool, str):
        record["tool"] = tool[:80]
    tool_input = event.get("tool_input") if isinstance(event.get("tool_input"), dict) else {}
    path = relative_path(tool_input.get("file_path") or tool_input.get("notebook_path"))
    if path:
        record["path"] = path
    if tool == "Bash":
        record["programs"] = program_names(tool_input.get("command"))
    response = event.get("tool_response")
    if isinstance(response, dict) and "success" in response:
        record["success"] = bool(response.get("success"))
    return record


def main() -> None:
    raw = sys.stdin.read(MAX_INPUT_BYTES)
    event = json.loads(raw) if raw.strip() else {}
    if not isinstance(event, dict):
        return
    record = build_record(event)
    day = record["ts"][:10]
    append_jsonl(TOOL_LOG_DIR / f"{day}.jsonl", json.dumps(record, ensure_ascii=False))


if __name__ == "__main__":
    try:
        main()
    except Exception:  # noqa: BLE001 - 記録の失敗で作業を止めない
        pass
    sys.exit(0)
