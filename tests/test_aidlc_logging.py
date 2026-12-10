"""ログの仕組みのテスト。実行：python3 -I -m unittest discover -s tests"""

from __future__ import annotations

import importlib.util
import json
import subprocess
import sys
import tempfile
import unittest
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT / "scripts"))

import aidlc_common  # noqa: E402

spec = importlib.util.spec_from_file_location("log_event", ROOT / ".claude" / "hooks" / "log_event.py")
log_event = importlib.util.module_from_spec(spec)
spec.loader.exec_module(log_event)


class HookRecordTest(unittest.TestCase):
    def test_bash_records_program_names_only(self):
        record = log_event.build_record({
            "hook_event_name": "PostToolUse",
            "session_id": "abc",
            "tool_name": "Bash",
            "tool_input": {"command": "AWS_SECRET_ACCESS_KEY=xyz aws s3 ls && git push origin main | tee out"},
        })
        self.assertEqual(record["programs"], ["aws", "git", "tee"])
        text = json.dumps(record)
        self.assertNotIn("xyz", text)
        self.assertNotIn("s3", text)
        self.assertNotIn("origin", text)

    def test_session_is_hashed(self):
        record = log_event.build_record({"hook_event_name": "Stop", "session_id": "session_secret_value"})
        self.assertNotIn("session_secret_value", json.dumps(record))
        self.assertEqual(len(record["session"]), 12)

    def test_paths_outside_repo_are_hidden(self):
        record = log_event.build_record({
            "hook_event_name": "PostToolUse", "tool_name": "Read",
            "tool_input": {"file_path": "/root/.aws/credentials"},
        })
        self.assertEqual(record["path"], "<outside>")

    def test_paths_inside_repo_are_relative(self):
        record = log_event.build_record({
            "hook_event_name": "PostToolUse", "tool_name": "Edit",
            "tool_input": {"file_path": str(ROOT / "aidlc" / "README.md"), "new_string": "secret body"},
        })
        self.assertEqual(record["path"], "aidlc/README.md")
        self.assertNotIn("secret body", json.dumps(record))

    def test_prompt_text_is_not_recorded(self):
        record = log_event.build_record({"hook_event_name": "UserPromptSubmit", "prompt": "職員番号 12345"})
        self.assertNotIn("12345", json.dumps(record, ensure_ascii=False))

    def test_hook_never_fails(self):
        result = subprocess.run(
            [sys.executable, "-I", str(ROOT / ".claude" / "hooks" / "log_event.py")],
            input="not json", text=True, capture_output=True,
        )
        self.assertEqual(result.returncode, 0)


class SecretDetectionTest(unittest.TestCase):
    def test_detects_common_secrets(self):
        for text in ["AKIAABCDEFGHIJKLMNOP", "123456789012", "user@example.com",
                     "ghp_abcdefghijklmnopqrstuvwxyz0123", "password=hunter2"]:
            self.assertTrue(aidlc_common.find_secrets(text), text)

    def test_plain_text_is_ok(self):
        self.assertFalse(aidlc_common.find_secrets("G1 の要件を承認"))


class DecisionLogTest(unittest.TestCase):
    def run_log(self, *args, log_path: Path):
        code = (
            "import sys, pathlib; sys.path.insert(0, sys.argv[1]);"
            "import aidlc_common, aidlc_log;"
            "aidlc_log.DECISIONS_LOG = pathlib.Path(sys.argv[2]);"
            "sys.exit(aidlc_log.main(sys.argv[3:]))"
        )
        return subprocess.run(
            [sys.executable, "-I", "-c", code, str(ROOT / "scripts"), str(log_path), *args],
            text=True, capture_output=True,
        )

    def test_rejects_secret_and_ai_approval(self):
        with tempfile.TemporaryDirectory() as tmp:
            log = Path(tmp) / "d.jsonl"
            base = ["--intent", "test-intent", "--phase", "inception"]
            ok = self.run_log(*base, "--type", "approval", "--actor", "human", "--gate", "G1",
                              "--summary", "要件を承認", log_path=log)
            self.assertEqual(ok.returncode, 0, ok.stderr)
            secret = self.run_log(*base, "--type", "report", "--actor", "ai",
                                  "--summary", "キーは AKIAABCDEFGHIJKLMNOP", log_path=log)
            self.assertEqual(secret.returncode, 2)
            ai_ok = self.run_log(*base, "--type", "approval", "--actor", "ai", "--gate", "G1",
                                 "--summary", "自分で承認", log_path=log)
            self.assertEqual(ai_ok.returncode, 2)
            lines = log.read_text(encoding="utf-8").splitlines()
            self.assertEqual(len(lines), 1)
            self.assertEqual(json.loads(lines[0])["gate"], "G1")


if __name__ == "__main__":
    unittest.main()
