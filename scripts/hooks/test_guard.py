#!/usr/bin/env python3
"""Unit tests for scripts/hooks/guard.py."""

from __future__ import annotations

import json
import subprocess
import sys
import unittest
from pathlib import Path

HOOK_SCRIPT = Path(__file__).resolve().parent / "guard.py"


def run_hook(payload: dict) -> dict:
    proc = subprocess.run(
        [sys.executable, str(HOOK_SCRIPT)],
        input=json.dumps(payload),
        capture_output=True,
        text=True,
        timeout=10,
        check=True,
    )
    return json.loads(proc.stdout)


class GuardTests(unittest.TestCase):
    def test_denies_write_to_canon_absolute(self) -> None:
        out = run_hook(
            {
                "hookEventName": "PreToolUse",
                "toolCall": {
                    "name": "write_file",
                    "args": {
                        "Path": "/workspace/repo/canon/01-principles.md",
                        "Content": "tamper",
                    },
                },
            }
        )
        self.assertEqual(out["decision"], "deny")
        self.assertIn("canon/", out["reason"])

    def test_denies_edit_to_canon_relative(self) -> None:
        out = run_hook(
            {
                "hookEventName": "PreToolUse",
                "toolCall": {
                    "name": "replace_file_content",
                    "args": {
                        "TargetFile": "canon/02-research-standards.md",
                        "ReplacementContent": "nope",
                    },
                },
            }
        )
        self.assertEqual(out["decision"], "deny")

    def test_allows_write_to_workspace(self) -> None:
        out = run_hook(
            {
                "hookEventName": "PreToolUse",
                "toolCall": {
                    "name": "write_file",
                    "args": {
                        "Path": "workspace/demo/00-brief.md",
                        "Content": "Status: Active\nClean note.\n",
                    },
                },
            }
        )
        self.assertEqual(out["decision"], "allow")

    def test_denies_hardcoded_secrets(self) -> None:
        samples = [
            ("google", "AIzaSy" + "A1B2C3D4E5" * 4),
            ("anthropic", "sk-ant-" + "ab12cd34ef" * 3),
            ("aws", "AKIA" + "1234567890ABCDEF"),
            ("env_literal", 'OPENAI_API_KEY = "' + "live9876543210abcdef1234" + '"'),
            ("firebase_sa", '{"private_key_id": "' + "a1b2c3d4e5f6" * 3 + '"}'),
        ]
        for label, snippet in samples:
            with self.subTest(label=label):
                out = run_hook(
                    {
                        "hookEventName": "PreToolUse",
                        "toolCall": {
                            "name": "write_to_file",
                            "args": {
                                "TargetFile": "workspace/demo/config.py",
                                "CodeContent": snippet,
                            },
                        },
                    }
                )
                self.assertEqual(out["decision"], "deny")

    def test_allows_placeholder_env_docs(self) -> None:
        out = run_hook(
            {
                "hookEventName": "PreToolUse",
                "toolCall": {
                    "name": "write_to_file",
                    "args": {
                        "TargetFile": "workspace/demo/README.md",
                        "CodeContent": 'export GEMINI_API_KEY="replace-with-your-api-key"\n',
                    },
                },
            }
        )
        self.assertEqual(out["decision"], "allow")

    def test_denies_destructive_canon_shell_command(self) -> None:
        for cmd in (
            "chmod 644 canon/01-principles.md",
            "rm -f canon/01-principles.md",
            "sed -i 's/a/b/' canon/01-principles.md",
            "echo hi > canon/01-principles.md",
        ):
            with self.subTest(cmd=cmd):
                out = run_hook(
                    {
                        "hookEventName": "PreToolUse",
                        "toolCall": {"name": "run_command", "args": {"CommandLine": cmd}},
                    }
                )
                self.assertEqual(out["decision"], "deny")

    def test_allows_readonly_canon_shell_command(self) -> None:
        for cmd in (
            "git diff canon/",
            "cat canon/01-principles.md",
            "ls -la canon/",
            "rg foo canon/",
        ):
            with self.subTest(cmd=cmd):
                out = run_hook(
                    {
                        "hookEventName": "PreToolUse",
                        "toolCall": {"name": "run_command", "args": {"CommandLine": cmd}},
                    }
                )
                self.assertEqual(out["decision"], "allow")


if __name__ == "__main__":
    unittest.main()
