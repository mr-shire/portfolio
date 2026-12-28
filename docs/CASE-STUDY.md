# Multi-Agent AI Orchestration System

**Technical Portfolio Case Study · Systems & AI Engineering**

---

## 1. Project Overview

I designed and built a clean, modular **5-agent multi-model AI orchestration system** capable of executing strategy research, technical operations, responsive web engineering, and independent cross-model risk auditing—governed by **mechanical Python guards, runtime lifecycle hooks, and automated GitHub CI security checks** rather than relying on prompt rules alone.

### Core Engineering Problems Solved
- **Prompt drift & skipped rules:** Replaced soft prose guidelines with hard-failing Python validators (`exit 1` on any violation) and `PreToolUse` runtime hooks.
- **Token & quota waste:** Introduced fast-path single-agent triage, adaptive effort tiers (`Medium` / `High` / `xhigh`), and zero peer wake-up loops.
- **Single-model blind spots:** Isolated an independent, fresh-context, cross-model text auditor (`@critic`) that evaluates written deliverables and code diffs without inheriting worker chat history.
- **Security & cloud cost risk:** Automated secret blocking, strict CSP/HSTS static-site validation, and `$0.00/month` static-first hosting guardrails.

---

## 2. System Architecture & 5-Agent Roster

Every mission executes inside an isolated `workspace/<mission-slug>/` directory with **exclusive file ownership** so agents never overwrite one another's work or modify canonical rules.

| Agent | Role | Model & Effort Strategy | Exclusive Write Scope | Responsibility |
| --- | --- | --- | --- | --- |
| `@manager` | **Orchestrator & Fast-Path Triage** | Primary model (`Medium` routine · `High` complex · `xhigh` finals) | `00-brief.md`, `executive-summary.md`, `lessons/index.md` | Routes quick questions to single-agent chat. For full missions, anchors the brief, records Git checkpoints, dispatches specialists, runs max 1 remediation pass, and delivers outputs. |
| `@strategy` | **Strategy, Market & Comms** | Primary model (`Medium` copy · `High` strategy/research · `xhigh` finals) | `01-strategy-comms.md` | Market/competitor research with verified primary URLs, `[Estimate]` unit economics, regulatory scans, positioning, and client/site copy. |
| `@techops` | **Operations, Security & Systems** | Primary model (`Medium` sync · `High` architecture · `xhigh` security) | `02-techops.md` | SOPs, cloud/security architecture, strict CSP/HSTS headers, dependency hygiene, and free-tier cost bounds. |
| `@builder` *(conditional)* | **Product & Web Builder** | Primary model (`Medium` tweaks · `High` builds · `xhigh` finals) | `03-build.md`, `site/` | Builds responsive CSP-pure HTML/CSS/JS sites and apps, verifies layouts in a headless browser, and bundles self-contained HTML previews. Skipped on research-only tasks. |
| `@critic` | **Independent Risk Auditor** | Separate provider reasoning model (`Medium` routine · `High` security/finals — fresh context) | `04-critic-audit.md` | Cross-model, **text-only** audit of `canon/`, `GUARDRAILS.md`, `00`–`03` briefs, and code diffs. Pauses explicitly if unavailable rather than substituting models. |

### Five-Stage Execution Flow

```mermaid
flowchart TD
    User["Principal / Operator"] --> Triage{"Fast-Path Triage (@manager)"}
    Triage -->|"Quick query / small edit"| Solo["Single-Agent Reply (Zero Swarm Overhead)"]
    Triage -->|"Full multi-domain mission"| S00["Stage 00: 00-brief.md + Git Checkpoint"]
    S00 --> S01["Stage 01: Parallel Specialists (@strategy, @techops, conditional @builder)"]
    S01 --> Gate["Mechanical Python Guards (guard.py + check_governance.py)"]
    Gate --> S02["Stage 02: Fresh-Context Cross-Model @critic (Text-Only Audit)"]
    S02 --> S03["Stage 03: Remediation (max_retries = 1) + Human Spend/Deploy Gate"]
    S03 --> S04["Stage 04: Synthesize, Update lessons/index.md, Commit & Deliver"]
    S04 --> User
```

---

## 3. How I Built & Hardened the GitHub Repository

A central goal was structuring multi-agent AI orchestration like a **production software repository**—with versioned governance, automated CI verification, and mechanical secret prevention.

### Step 1: Repository Layout & Separation of Concerns
```text
portfolio/
├── AGENTS.md                        # 5-agent roster, effort tiers & 5-stage contract
├── GUARDRAILS.md                    # Hard operational, secret, spend & free-tier rules
├── canon/                           # Read-only canonical principles & evidence rules
├── pyproject.toml                   # Python 3.12 Ruff lint configuration
├── .gitignore                       # Blocks .env*, key files, caches & OS dotfiles
├── .gitleaks.toml                   # Secret-scanner rules & test-fixture allowlist
├── .pre-commit-config.yaml          # Local pre-commit hooks (JSON/YAML/large files/Ruff/Gitleaks)
├── .github/workflows/
│   ├── ci.yml                       # PR canon/ lock, Ruff, governance validator & unit tests
│   └── secret-scan.yml              # Full-history Gitleaks secret scanning
├── .agents/
│   ├── hooks.json                   # PreToolUse runtime guard wiring
│   ├── workflows/run-mission.md     # Autonomous 5-stage workflow definition
│   └── skills/                      # 5 isolated specialist skills + HTML preview bundler
├── scripts/
│   ├── hooks/guard.py               # Runtime canon/ immutability & secret blocker
│   ├── hooks/test_guard.py          # Hook unit tests
│   ├── check_governance.py          # Canonical file & static-site CSP/header validator
│   └── test_check_governance.py     # Governance validator unit tests
├── lessons/index.md                 # Append-only verified cross-mission ledger
├── docs/                            # Technical case study & static showcase webpage
└── workspace/                       # Isolated per-mission output folders
```

### Step 2: Preventing Secret Leaks (`.gitignore` + `.gitleaks.toml` + `guard.py`)
- **`.gitignore`:** Explicitly ignores `.env`, `.env.*`, `*.pem`, `*.key`, `*service-account*.json`, `*firebase-adminsdk*.json`, `credentials*.json`, `node_modules/`, `__pycache__/`, and `.ruff_cache/`.
- **Runtime `PreToolUse` Guard (`scripts/hooks/guard.py`):** Intercepts file writes and shell commands locally—blocking edits or destructive commands (`chmod`, `rm`, `mv`, `sed -i`, redirects) targeting `canon/`, and blocking hardcoded API keys (Google/Gemini, Anthropic, OpenAI/Stripe, AWS, Slack, GitHub PATs, Firebase `private_key_id`, private key blocks, and hardcoded env literals) before they touch disk.
- **`.gitleaks.toml`:** Extends Gitleaks defaults while allowlisting only synthetic unit-test fixtures inside `scripts/hooks/test_guard.py`.

### Step 3: Local Pre-Commit & Linting (`.pre-commit-config.yaml` + `pyproject.toml`)
- Enforces `check-json`, `check-yaml`, `check-merge-conflict`, `check-added-large-files` (`--maxkb=2048`), `detect-private-key`, `ruff-check` (`E`, `F`, `I`, `B`, `UP` targeting Python 3.12), and local `gitleaks` before commits leave the developer environment.

### Step 4: Automated GitHub Actions CI & Security Workflows
Two least-privilege workflows (`permissions: contents: read`) run automatically on every push and pull request to `main`:
1. **`.github/workflows/ci.yml`:**
   - Checks out full history (`fetch-depth: 0`).
   - **Canonical PR Immutability Gate:** Fails the build immediately if `git diff --name-only origin/<base>...HEAD -- canon/` shows any change to `canon/`.
   - Runs `ruff check scripts/`.
   - Runs `scripts/check_governance.py` to mechanically confirm canonical files exist, every static-site `firebase.json` enforces strict CSP (`default-src 'self'`, `script-src 'self'`, `object-src 'none'`, `frame-ancestors 'none'`, zero `unsafe-inline`/`unsafe-eval`), HSTS, `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy`, `Permissions-Policy`, and `!**/.well-known/**`, and paired `index.html` files contain zero inline `<style>` or executable `<script>` blocks.
   - Runs all Python `unittest` suites (`test_guard.py`, `test_check_governance.py`).
2. **`.github/workflows/secret-scan.yml`:**
   - Runs `gitleaks/gitleaks-action@v3` across the full Git history on every push, pull request, and manual dispatch.

### Step 5: Least-Privilege Git Workflow
- Repository access uses scoped credentials stored only in runtime environment secrets (never committed or written into `.git/config`).
- Missions record clean baseline commits, stage only intended files, verify `git diff canon/` is empty, and push atomic commits to `main`.

---

## 4. Mechanical Locks vs. Policy Rules

| Control Area | Mechanical Lock (Code / Hook / CI) | Policy & Human Oversight |
| --- | --- | --- |
| **Canonical rule immutability** | `PreToolUse` hook denies edits/destructive shell ops; GitHub PR CI fails on diffs | Read-only conventions (`chmod 0444`) |
| **Secret prevention** | Local `PreToolUse` regex blocker + `.gitignore` + `pre-commit` + GitHub Gitleaks | Zero-secret rule across all deliverables |
| **Web security headers** | `check_governance.py` validates `firebase.json` headers & zero inline JS/CSS in CI | Static-first, minimal-dependency builds |
| **External spend & deploys** | Environment-only keys + static-first hosting defaults | Hard-blocker human pause before any spend or live deploy |

---

## 5. Quick Verification Commands (`$0` Spend)

```bash
# 1. Confirm canonical rules are untouched
test "$(git diff canon/ | wc -c)" -eq 0 && echo "CANON_OK"

# 2. Lint & compile Python guards
ruff check scripts/
python3 -m py_compile scripts/*.py scripts/hooks/*.py

# 3. Run governance header validator & unit test suites
python3 scripts/check_governance.py --json
python3 -m unittest discover -s scripts -p "test_*.py" -v
```
