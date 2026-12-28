#!/usr/bin/env python3
"""Runtime lifecycle hook guard for the 5-agent orchestration framework.

Enforces two zero-quota mechanical guardrails via stdin/stdout JSON:
  1. Hard-blocks file writes, edits, and destructive shell commands targeting
     canonical read-only `canon/`.
  2. Blocks obvious hardcoded API keys, PATs, service-account keys, and private
     key blocks before they hit disk.

Always exits 0 with valid JSON so policy decisions (`decision: "deny"`) behave
predictably under fail-open workspace hook runners.
"""

from __future__ import annotations

import json
import re
import sys
from typing import Any

WRITE_TOOLS = {"write_file", "edit_file", "write_to_file", "replace_file_content"}

CANON_PATH_RE = re.compile(r"(^|[/\\])canon([/\\]|$)")

SECRET_PATTERNS: tuple[tuple[str, re.Pattern[str]], ...] = (
    ("Google/Gemini API key", re.compile(r"\bAIzaSy[0-9A-Za-z_-]{30,}\b")),
    ("GitHub classic PAT", re.compile(r"\bghp_[0-9A-Za-z]{30,}\b")),
    ("GitHub fine-grained PAT", re.compile(r"\bgithub_pat_[0-9A-Za-z_]{30,}\b")),
    ("Anthropic API key", re.compile(r"\bsk-ant-[0-9A-Za-z_-]{20,}\b")),
    ("Live provider secret key", re.compile(r"\b(?:sk|rk)_(?:live|test)_[0-9A-Za-z]{20,}\b")),
    ("OpenAI/project secret key", re.compile(r"\bsk-proj-[0-9A-Za-z_-]{20,}\b")),
    ("AWS access key ID", re.compile(r"\bAKIA[0-9A-Z]{16}\b")),
    ("Slack token", re.compile(r"\bxox[baprs]-[0-9A-Za-z-]{16,}\b")),
    ("Firebase service-account key", re.compile(r'"private_key_id"\s*:\s*"[0-9a-f]{24,}"')),
    (
        "Hardcoded API key assignment",
        re.compile(
            r"""\b(?:GEMINI_API_KEY|ANTHROPIC_API_KEY|OPENAI_API_KEY|API_SECRET_KEY)\s*=\s*["'](?!\[|your|replace|dummy|test|example|\$)[0-9A-Za-z_.:-]{20,}["']""",
            re.IGNORECASE,
        ),
    ),
    ("Private key block", re.compile(r"-----BEGIN [A-Z0-9 ]*PRIVATE KEY-----")),
)

DESTRUCTIVE_CANON_SHELL_RES: tuple[re.Pattern[str], ...] = (
    re.compile(r"\bchmod\b[^\n;|&]*\bcanon(?:[/\\\s]|$)"),
    re.compile(r"\brm\b[^\n;|&]*\bcanon(?:[/\\\s]|$)"),
    re.compile(r"\bmv\b[^\n;|&]*\bcanon(?:[/\\\s]|$)"),
    re.compile(r"\btruncate\b[^\n;|&]*\bcanon(?:[/\\\s]|$)"),
    re.compile(r"\bsed\s+-[^\n;|&]*i[^\n;|&]*\bcanon(?:[/\\\s]|$)"),
    re.compile(r"\btee\b[^\n;|&]*\bcanon(?:[/\\\s]|$)"),
    re.compile(r"(?:>>?|\bcp\b[^\n;|&]+)\s*[^\s;|&]*canon[/\\]"),
    re.compile(r"(?:>>?)\s*['\"]?(?:\./)?canon(?:[/\\]|$)"),
)


def emit(payload: dict[str, Any]) -> int:
    sys.stdout.write(json.dumps(payload))
    sys.stdout.flush()
    return 0


def _extract_path(args: dict[str, Any]) -> str:
    for key in ("Path", "TargetFile", "path", "target_file"):
        val = args.get(key)
        if isinstance(val, str) and val.strip():
            return val.strip()
    return ""


def _extract_written_text(args: dict[str, Any]) -> str:
    parts: list[str] = []
    for key in ("Content", "CodeContent", "Replacement", "ReplacementContent"):
        val = args.get(key)
        if isinstance(val, str):
            parts.append(val)
    return "\n".join(parts)


def _is_canon_path(path_str: str) -> bool:
    if not path_str:
        return False
    normalized = path_str.replace("\\", "/")
    return bool(CANON_PATH_RE.search(normalized))


def _find_secret(text: str) -> str | None:
    if not text:
        return None
    for label, pattern in SECRET_PATTERNS:
        if pattern.search(text):
            return label
    return None


def _is_destructive_canon_command(cmd: str) -> bool:
    if not cmd or "canon" not in cmd:
        return False
    return any(pattern.search(cmd) for pattern in DESTRUCTIVE_CANON_SHELL_RES)


def handle_pre_tool_use(payload: dict[str, Any]) -> dict[str, Any]:
    tool_call = payload.get("toolCall") or {}
    tool_name = str(tool_call.get("name") or "")
    args = tool_call.get("args") or {}
    if not isinstance(args, dict):
        return {"decision": "allow"}

    if tool_name in WRITE_TOOLS:
        target_path = _extract_path(args)
        if _is_canon_path(target_path):
            return {
                "decision": "deny",
                "reason": (
                    f"Blocked by canon-protection hook: `{target_path}` is "
                    "inside read-only `canon/`. Canonical files must never be modified."
                ),
            }
        secret_label = _find_secret(_extract_written_text(args))
        if secret_label:
            return {
                "decision": "deny",
                "reason": (
                    f"Blocked by secret-hygiene hook: detected possible {secret_label}. "
                    "Store secrets only in environment variables or secret managers."
                ),
            }
        return {"decision": "allow"}

    if tool_name == "run_command":
        cmd = str(args.get("CommandLine") or "")
        if _is_destructive_canon_command(cmd):
            return {
                "decision": "deny",
                "reason": (
                    "Blocked by canon-protection hook: command appears to mutate "
                    "or chmod read-only `canon/`."
                ),
            }
        return {"decision": "allow"}

    return {"decision": "allow"}


def main() -> int:
    try:
        raw = sys.stdin.read()
        if not raw.strip():
            return emit({})
        payload = json.loads(raw)
        if not isinstance(payload, dict):
            return emit({})

        event = str(payload.get("hookEventName") or "")
        if event == "PreToolUse":
            return emit(handle_pre_tool_use(payload))
        return emit({})
    except Exception as exc:  # noqa: BLE001 — fail-safe JSON output
        return emit({"decision": "allow", "reason": f"hook internal skip: {type(exc).__name__}"})


if __name__ == "__main__":
    raise SystemExit(main())
