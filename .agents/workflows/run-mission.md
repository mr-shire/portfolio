---
description: Launch the autonomous 5-agent orchestration pipeline (@manager, @strategy, @techops, conditional @builder, and fresh-context cross-model @critic) while keeping canon/ strictly read-only.
---

# Autonomous 5-Stage Mission Workflow

1. **Fast-Path Triage:** Keep simple questions, quick lookups, small edits, and drafts in single-agent chat (no swarm, no `workspace/<slug>/`, no `@critic`).
2. **Stage 00 (`@manager`):** Anchor scope, `canon/`, `GUARDRAILS.md`, and `lessons/index.md` into `workspace/<slug>/00-brief.md` and record a baseline Git checkpoint.
3. **Stage 01 (`@strategy`, `@techops`, conditional `@builder`):** Execute concurrently with exclusive write scopes (`01`–`03`) and peer `@mention` wake-ups disabled. Skip `@builder` on research-only missions.
4. **Stage 02 (`@critic` — Fresh Context, Cross-Model, Text-Only):** Audit `canon/`, `GUARDRAILS.md`, `00`–`03`, and code diffs into `workspace/<slug>/04-critic-audit.md`. Pause explicitly if the cross-model auditor is unavailable—never silently substitute.
5. **Stage 03–04 (`@manager`):** Remediate substantive defects (`max_retries = 1`), synthesize `workspace/<slug>/executive-summary.md`, update `lessons/index.md`, verify `git diff canon/` is empty, commit cleanly, and deliver outputs.
