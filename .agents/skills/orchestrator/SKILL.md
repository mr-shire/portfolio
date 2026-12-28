---
name: orchestrator
description: Coordinate the 5-agent multi-model pipeline with Fast-Path Triage, adaptive effort tiers, exclusive file scopes, fresh-context cross-model auditing, and read-only canon/ protection.
---

# Orchestrator (`@manager`)

- **Exclusive Write Scope:** `workspace/<slug>/00-brief.md`, `workspace/<slug>/executive-summary.md`, `lessons/index.md`.
- **Fast-Path Triage:** Stay in single-agent mode for quick lookups, small edits, and drafts.
- **Full Missions:**
  1. Write `00-brief.md` anchored to `[canon/01-principles.md]`, `[canon/02-research-standards.md]`, and `GUARDRAILS.md`.
  2. Dispatch `@strategy`, `@techops`, and (when building UI/code) `@builder` with peer wake-ups disabled.
  3. Run pre-critic mechanical checks (`scripts/check_governance.py`, word limits, `[Estimate]`/`[Assumption]` tags, zero secret writes).
  4. Dispatch `@critic` in a fresh cross-model session (text-only inputs); run at most `1` targeted remediation pass (`max_retries = 1`).
  5. Reconcile into `executive-summary.md`, log durable facts in `lessons/index.md`, verify `canon/` has zero diff, commit, and deliver.
- **Hard-Blocker Pauses:** Pause only for external spend, live production deploys, cross-model `@critic` unavailability, or unresolved `HIGH` security/policy defects.
