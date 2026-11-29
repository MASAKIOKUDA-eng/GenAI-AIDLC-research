"""AI-DLC の記録で共通に使う処理（標準ライブラリだけを使う）。"""

from __future__ import annotations

import os
import re
from datetime import datetime, timedelta, timezone
from pathlib import Path

JST = timezone(timedelta(hours=9))

REPO_ROOT = Path(__file__).resolve().parent.parent
LOG_DIR = REPO_ROOT / "aidlc" / "logs"
DECISIONS_LOG = LOG_DIR / "decisions.jsonl"
TOOL_LOG_DIR = LOG_DIR / "tool-use"
CURRENT_INTENT_FILE = REPO_ROOT / "aidlc" / "current-intent"

INTENT_ID_RE = re.compile(r"^[a-z0-9][a-z0-9_-]{2,63}$")

# 記録に残してはいけない値のパターン。見つかったら書き込まない／伏せる。
SECRET_PATTERNS = [
    re.compile(r"AKIA[0-9A-Z]{16}"),  # AWS アクセスキー
    re.compile(r"ASIA[0-9A-Z]{16}"),  # AWS 一時アクセスキー
    re.compile(r"\b\d{12}\b"),  # AWS アカウント ID
    re.compile(r"gh[pousr]_[A-Za-z0-9]{20,}"),  # GitHub トークン
    re.compile(r"github_pat_[A-Za-z0-9_]{20,}"),
    re.compile(r"sk-[A-Za-z0-9_-]{20,}"),  # 各種 API キー
    re.compile(r"xox[abprs]-[A-Za-z0-9-]{10,}"),  # Slack トークン
    re.compile(r"-----BEGIN [A-Z ]*PRIVATE KEY-----"),
    re.compile(r"[A-Za-z0-9._%+-]+@[A-Za-z0-9.-]+\.[A-Za-z]{2,}"),  # メールアドレス
    re.compile(r"(?i)(password|passwd|secret|token|api[_-]?key)\s*[:=]\s*\S+"),
    re.compile(r"(?i)arn:aws[a-z-]*:[a-z0-9-]*:[a-z0-9-]*:\d{12}:"),
]


def now_iso() -> str:
    return datetime.now(JST).isoformat(timespec="seconds")


def find_secrets(text: str) -> list[str]:
    """見つかったパターンの種類だけを返す（値そのものは返さない）。"""
    return [p.pattern[:24] for p in SECRET_PATTERNS if p.search(text)]


def current_intent() -> str:
    """今作業中の intent の ID。未設定や不正な値なら "unassigned"。"""
    try:
        value = CURRENT_INTENT_FILE.read_text(encoding="utf-8").strip()
    except OSError:
        return "unassigned"
    return value if INTENT_ID_RE.match(value) else "unassigned"


def append_jsonl(path: Path, line: str) -> None:
    """1行を追記する。ファイルは作成者だけが書ける権限で作る。"""
    path.parent.mkdir(parents=True, exist_ok=True)
    fd = os.open(path, os.O_WRONLY | os.O_APPEND | os.O_CREAT, 0o644)
    with os.fdopen(fd, "a", encoding="utf-8") as f:
        f.write(line.rstrip("\n") + "\n")
