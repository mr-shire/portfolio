#!/usr/bin/env python3
"""Mechanical governance & static-site security validator.

Checks:
1. Canonical `canon/` files exist and remain readable.
2. Every static site `firebase.json` (`docs/firebase.json` and
   `workspace/*/site/firebase.json`) is valid JSON, preserves
   `!**/.well-known/**`, and enforces hardened security headers
   (CSP without unsafe-inline scripts, HSTS, X-Frame-Options: DENY,
   X-Content-Type-Options: nosniff, Referrer-Policy, Permissions-Policy).
3. Paired `index.html` files contain zero inline `<style>` or non-JSON-LD
   `<script>` tags.
"""

from __future__ import annotations

import argparse
import json
from html.parser import HTMLParser
from pathlib import Path

REQUIRED_HEADERS = {
    "Content-Security-Policy",
    "Strict-Transport-Security",
    "X-Frame-Options",
    "X-Content-Type-Options",
    "Referrer-Policy",
    "Permissions-Policy",
}

REQUIRED_CSP_TOKENS = (
    "default-src 'self'",
    "script-src 'self'",
    "object-src 'none'",
    "frame-ancestors 'none'",
)


class _InlineAssetScanner(HTMLParser):
    def __init__(self) -> None:
        super().__init__()
        self.inline_styles = 0
        self.inline_scripts = 0

    def handle_starttag(self, tag: str, attrs: list[tuple[str, str | None]]) -> None:
        low = tag.lower()
        ad = {k.lower(): (v or "") for k, v in attrs}
        if low == "style":
            self.inline_styles += 1
        elif low == "script":
            if not ad.get("src") and ad.get("type", "").strip().lower() != "application/ld+json":
                self.inline_scripts += 1


def check_firebase_config(path: Path) -> list[str]:
    errors: list[str] = []
    try:
        data = json.loads(path.read_text(encoding="utf-8"))
    except (OSError, json.JSONDecodeError) as exc:
        return [f"{path}: invalid JSON ({exc})"]

    hosting = data.get("hosting")
    if not isinstance(hosting, dict):
        return [f"{path}: missing top-level 'hosting' object"]

    ignore_list = hosting.get("ignore") or []
    if "!**/.well-known/**" not in ignore_list:
        errors.append(f"{path}: hosting.ignore must include '!**/.well-known/**'")

    headers_map: dict[str, str] = {}
    for rule in hosting.get("headers") or []:
        if isinstance(rule, dict) and rule.get("source") in ("**", "/**"):
            for item in rule.get("headers") or []:
                if isinstance(item, dict) and item.get("key"):
                    headers_map[str(item["key"])] = str(item.get("value") or "")

    missing = sorted(REQUIRED_HEADERS - set(headers_map))
    if missing:
        errors.append(f"{path}: missing required headers: {', '.join(missing)}")

    csp = headers_map.get("Content-Security-Policy", "")
    for token in REQUIRED_CSP_TOKENS:
        if token not in csp:
            errors.append(f"{path}: CSP missing required directive '{token}'")
    if "unsafe-inline" in csp or "unsafe-eval" in csp:
        errors.append(f"{path}: CSP must not allow unsafe-inline or unsafe-eval")

    if headers_map.get("X-Frame-Options", "").upper() != "DENY":
        errors.append(f"{path}: X-Frame-Options must be DENY")
    if headers_map.get("X-Content-Type-Options", "").lower() != "nosniff":
        errors.append(f"{path}: X-Content-Type-Options must be nosniff")

    return errors


def check_site_html(index_path: Path) -> list[str]:
    scanner = _InlineAssetScanner()
    scanner.feed(index_path.read_text(encoding="utf-8"))
    errors: list[str] = []
    if scanner.inline_styles > 0:
        errors.append(f"{index_path}: found {scanner.inline_styles} inline <style> tag(s) (violates strict CSP)")
    if scanner.inline_scripts > 0:
        errors.append(
            f"{index_path}: found {scanner.inline_scripts} inline <script> tag(s) (violates strict CSP)"
        )
    return errors


def run_governance_checks(repo_root: Path) -> tuple[bool, dict[str, object]]:
    errors: list[str] = []

    canon_files = [
        repo_root / "canon" / "01-principles.md",
        repo_root / "canon" / "02-research-standards.md",
    ]
    for cf in canon_files:
        if not cf.is_file():
            errors.append(f"Missing canonical file: {cf}")

    firebase_configs: list[Path] = []
    docs_cfg = repo_root / "docs" / "firebase.json"
    if docs_cfg.is_file():
        firebase_configs.append(docs_cfg)
    ws_dir = repo_root / "workspace"
    if ws_dir.is_dir():
        firebase_configs.extend(sorted(ws_dir.glob("*/site/firebase.json")))

    checked_sites: list[str] = []
    for cfg in firebase_configs:
        checked_sites.append(str(cfg.relative_to(repo_root)))
        errors.extend(check_firebase_config(cfg))
        index_html = cfg.parent / "index.html"
        if index_html.is_file():
            errors.extend(check_site_html(index_html))

    report: dict[str, object] = {
        "ok": len(errors) == 0,
        "canon_files_checked": len(canon_files),
        "firebase_sites_checked": checked_sites,
        "errors": errors,
    }
    return len(errors) == 0, report


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description="Verify canonical governance and static-site security headers.")
    parser.add_argument(
        "--root",
        default=str(Path(__file__).resolve().parents[1]),
        help="Repository root directory.",
    )
    parser.add_argument("--json", action="store_true", help="Print JSON summary.")
    args = parser.parse_args(argv)

    ok, report = run_governance_checks(Path(args.root).resolve())
    if args.json:
        print(json.dumps(report, indent=2))
    else:
        sites = report["firebase_sites_checked"]
        if ok:
            print(f"GOVERNANCE_OK: verified {report['canon_files_checked']} canon files and {len(sites)} site(s).")
        else:
            print("GOVERNANCE_FAILED:")
            for err in report["errors"]:
                print(f"  - {err}")
    return 0 if ok else 1


if __name__ == "__main__":
    raise SystemExit(main())
