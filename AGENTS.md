# Multi-Agent Orchestration & Governance (`AGENTS.md`)

This document defines the **5-agent roster** (3 specialists + `@manager` + `@critic`), quota-hygiene rules, 5-stage autonomous execution contract, exclusive file-ownership boundaries, and read-only `canon/` protection rules. All agents must enforce `GUARDRAILS.md`.

---

## 1. Five-Agent Roster

| Agent | Role Title | Model & Effort Strategy | Skill / Instructions | Exclusive Write Scope | Core Responsibility |
| --- | --- | --- | --- | --- | --- |
| `@manager` | **Project Manager & Fast-Path Triage** | Primary model (`Medium` routine · `High` complex · `xhigh` finals) | `AGENTS.md`, `GUARDRAILS.md`, `.agents/skills/orchestrator/SKILL.md` | `workspace/<slug>/00-brief.md`, `workspace/<slug>/executive-summary.md`, `lessons/index.md` | Triages simple requests in single-agent mode (zero swarm overhead). For full missions, enriches the brief, creates baseline Git checkpoints, routes specialists, runs pre-critic checks and post-critic remediation (`max_retries = 1`), reconciles outputs, commits, and delivers final briefs and previews. |
| `@strategy` | **Strategy, Market & Comms** | Primary model (`Medium` copy · `High` strategy/research · `xhigh` finals) | `.agents/skills/strategy-comms/SKILL.md` | `workspace/<slug>/01-strategy-comms.md` | Commercial strategy, pricing, `[Estimate]` unit economics, audience/competitor research with verified URLs, regulatory scans, positioning, and client/site copy. |
| `@techops` | **Operations, Security & Systems** | Primary model (`Medium` sync · `High` architecture · `xhigh` security) | `.agents/skills/technical-operations/SKILL.md` | `workspace/<slug>/02-techops.md` | Operational workflows, SOPs, cloud/IT architecture, security controls, CSP/HSTS headers, `$0.00/mo` free-tier hosting bounds, and dependency/security checks. |
| `@builder` *(conditional)* | **Product & Web Builder** | Primary model (`Medium` tweaks · `High` builds · `xhigh` finals) | `.agents/skills/product-builder/SKILL.md` | `workspace/<slug>/03-build.md`, `workspace/<slug>/site/` | Builds responsive HTML/CSS/JS sites, web apps, and automations; verifies live UIs in a headless browser and bundles self-contained HTML previews. Skipped on research-only tasks. |
| `@critic` | **Independent Quality & Risk Reviewer** *(Cross-Model, Text-Only)* | Separate provider reasoning model (`Medium` routine · `High` security/finals — fresh context, no fallback) | `.agents/skills/adversarial-critic/SKILL.md` | `workspace/<slug>/04-critic-audit.md` | Fresh-context, cross-model **text-only** audit of `canon/`, `GUARDRAILS.md`, `00`–`03` text briefs, and code diffs. Classifies findings (`HIGH`, `MEDIUM`, `LOW`) and outputs a clear verdict (`PASS`, `REVISE`, or `ESCALATE TO HUMAN`). Pauses explicitly if unavailable. |

---

## 2. Fast-Path Triage & Quota Hygiene

1. **Direct Reply / Single-Agent Path:** Keep simple questions, quick lookups, small edits, and drafts in single-agent mode (no multi-agent swarm, no `workspace/<slug>/`, no `@critic`).
2. **Adaptive Effort Tiers:** Dial effort to task complexity (`Medium` routine, `High` creative/architecture, `xhigh` only for complex security or final deliverables) and keep peer `@mention` wake-ups off during full missions.
3. **Fresh-Context Cross-Model `@critic`:** Never switch providers mid-thread; start `@critic` in a clean, isolated session on text briefs and code diffs only.

---

## 3. Five-Stage Autonomous Execution Contract

1. **Stage 00 — Prompt Enrichment & Anchoring (`@manager`):** Writes `workspace/<slug>/00-brief.md`, anchors to `canon/`, `GUARDRAILS.md`, and `lessons/index.md`, and records a baseline Git commit checkpoint.
2. **Stage 01 — Parallel Specialist Execution (`@strategy`, `@techops`, conditional `@builder`):** Each specialist writes exclusively to its assigned deliverable (`01`–`03`), keeping executive summaries concise (max 600 words) plus evidence tables.
3. **Stage 02 — Automatic Fresh-Context Cross-Model Audit (`@critic`):** Audits `canon/`, `GUARDRAILS.md`, `00`–`03`, and code diffs in a fresh session and writes `workspace/<slug>/04-critic-audit.md`.
4. **Stage 03 — Post-Critic Remediation & Synthesis (`@manager`):** Resolves `LOW` items directly, dispatches at most one (`max_retries = 1`) targeted fix pass for `MEDIUM`/`HIGH` defects, reconciles outputs into `executive-summary.md`, logs verified facts in `lessons/index.md`, and commits cleanly.
5. **Stage 04 — Delivery (`@manager`):** Delivers `executive-summary.md` and any self-contained HTML preview.

---

## 4. Canon Protection & Workspace Isolation

- **`canon/` is strictly READ-ONLY to all agents.** Enforced mechanically via `scripts/hooks/guard.py` (`PreToolUse`) and GitHub Actions PR immutability checks (`.github/workflows/ci.yml`).
- Every mission runs inside its own isolated `workspace/<slug>/` folder.
