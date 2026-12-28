#!/usr/bin/env python3
"""Unit tests for scripts/check_governance.py."""

from __future__ import annotations

import json
import sys
import tempfile
import unittest
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parent))
import check_governance  # noqa: E402


class CheckGovernanceTests(unittest.TestCase):
    def _make_valid_repo(self, root: Path) -> None:
        (root / "canon").mkdir(parents=True)
        (root / "canon" / "01-principles.md").write_text("# Principles\n", encoding="utf-8")
        (root / "canon" / "02-research-standards.md").write_text("# Standards\n", encoding="utf-8")

        site = root / "workspace" / "demo" / "site"
        site.mkdir(parents=True)
        (site / "index.html").write_text(
            '<!DOCTYPE html><html><head><link rel="stylesheet" href="styles.css"></head>'
            '<body><script src="app.js" defer></script></body></html>',
            encoding="utf-8",
        )
        (site / "firebase.json").write_text(
            json.dumps(
                {
                    "hosting": {
                        "public": ".",
                        "ignore": ["firebase.json", "**/.*", "!**/.well-known/**"],
                        "headers": [
                            {
                                "source": "**",
                                "headers": [
                                    {
                                        "key": "Content-Security-Policy",
                                        "value": "default-src 'self'; script-src 'self'; style-src 'self'; object-src 'none'; frame-ancestors 'none'",
                                    },
                                    {"key": "Strict-Transport-Security", "value": "max-age=31536000"},
                                    {"key": "X-Frame-Options", "value": "DENY"},
                                    {"key": "X-Content-Type-Options", "value": "nosniff"},
                                    {"key": "Referrer-Policy", "value": "strict-origin-when-cross-origin"},
                                    {"key": "Permissions-Policy", "value": "geolocation=()"},
                                ],
                            }
                        ],
                    }
                }
            ),
            encoding="utf-8",
        )

    def test_valid_repo_passes(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_valid_repo(root)
            ok, report = check_governance.run_governance_checks(root)
            self.assertTrue(ok, report)

    def test_flags_unsafe_csp_and_inline_script(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_valid_repo(root)
            site = root / "workspace" / "demo" / "site"
            (site / "index.html").write_text(
                "<!DOCTYPE html><html><body><script>alert(1)</script></body></html>",
                encoding="utf-8",
            )
            cfg = json.loads((site / "firebase.json").read_text(encoding="utf-8"))
            cfg["hosting"]["headers"][0]["headers"][0]["value"] = "default-src 'self'; script-src 'unsafe-inline'"
            (site / "firebase.json").write_text(json.dumps(cfg), encoding="utf-8")

            ok, report = check_governance.run_governance_checks(root)
            self.assertFalse(ok)
            joined = "\n".join(report["errors"])
            self.assertIn("unsafe-inline", joined)
            self.assertIn("inline <script>", joined)

    def test_flags_missing_canon_file(self) -> None:
        with tempfile.TemporaryDirectory() as tmp:
            root = Path(tmp)
            self._make_valid_repo(root)
            (root / "canon" / "01-principles.md").unlink()
            ok, report = check_governance.run_governance_checks(root)
            self.assertFalse(ok)
            self.assertTrue(any("01-principles.md" in e for e in report["errors"]))


if __name__ == "__main__":
    unittest.main()
