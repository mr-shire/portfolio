# Multi-Agent AI Orchestration System

A clean, modular **5-agent multi-model AI orchestration framework** built with **mechanical Python guardrails, runtime lifecycle hooks, fresh-context cross-model auditing, and automated GitHub CI security checks**.

> **Case Study & Showcase:** Read the architecture and GitHub hardening walkthrough in [`docs/CASE-STUDY.md`](docs/CASE-STUDY.md), or publish the static showcase webpage in [`docs/index.html`](docs/index.html) via GitHub Pages (`main` → `/docs`).

---

## Five-Agent Roster

| Agent | Role | Exclusive Write Scope | Model Strategy |
| --- | --- | --- | --- |
| `@manager` | Project Manager & Fast-Path Triage | `workspace/<slug>/00-brief.md`, `executive-summary.md`, `lessons/index.md` | Primary model (`Medium` routine · `High` complex · `xhigh` finals) |
| `@strategy` | Strategy, Market & Comms | `workspace/<slug>/01-strategy-comms.md` | Primary model (`Medium` copy · `High` research/strategy · `xhigh` finals) |
| `@techops` | Operations, Security & Systems | `workspace/<slug>/02-techops.md` | Primary model (`Medium` sync · `High` architecture · `xhigh` security) |
| `@builder` *(conditional)* | Product & Web Builder | `workspace/<slug>/03-build.md`, `workspace/<slug>/site/` | Primary model (skipped on research-only tasks) |
| `@critic` | Independent Risk & Quality Auditor *(Text-Only)* | `workspace/<slug>/04-critic-audit.md` | Separate provider reasoning model (strictly fresh context, no fallback) |

---

## Repository Layout

```text
├── AGENTS.md                        # 5-agent roster, effort tiers & 5-stage contract
├── GUARDRAILS.md                    # Hard operational, secret, spend & free-tier rules
├── canon/                           # Read-only canonical engineering & evidence rules
│   ├── 01-principles.md
│   └── 02-research-standards.md
├── .agents/
│   ├── hooks.json                   # PreToolUse runtime guard wiring
│   ├── workflows/run-mission.md     # 5-stage autonomous workflow contract
│   └── skills/                      # 5 isolated specialist skills + HTML preview bundler
├── scripts/
│   ├── hooks/guard.py               # Runtime canon/ immutability & secret blocker
│   ├── hooks/test_guard.py          # Hook unit tests
│   ├── check_governance.py          # Canonical file & static-site CSP/header validator
│   └── test_check_governance.py     # Governance validator unit tests
├── lessons/index.md                 # Append-only verified cross-mission ledger
├── docs/                            # Technical case study & static portfolio webpage
└── .github/workflows/               # Automated CI (canon/ PR lock, Ruff, tests) + Gitleaks
```

---

## Mechanical Governance Controls

- **Runtime Tool Guard ([`scripts/hooks/guard.py`](scripts/hooks/guard.py)):** Blocks writes or destructive shell commands targeting `canon/` and catches hardcoded provider API keys, PATs, and private keys before they hit disk.
- **Static-Site Security Validator ([`scripts/check_governance.py`](scripts/check_governance.py)):** Enforces strict CSP (`script-src 'self'`, `object-src 'none'`, `frame-ancestors 'none'`, zero inline scripts/styles), HSTS, `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy`, and `Permissions-Policy`.
- **GitHub Actions CI ([`.github/workflows/ci.yml`](.github/workflows/ci.yml) & [`secret-scan.yml`](.github/workflows/secret-scan.yml)):** Fails pull requests that modify `canon/`, runs Ruff linting, runs `check_governance.py`, executes unit tests, and scans full commit history with Gitleaks.

---

## Quick Local Verification (`$0` Spend)

```bash
# 1. Lint & syntax-check
ruff check scripts/
python3 -m py_compile scripts/*.py scripts/hooks/*.py

# 2. Verify canonical governance & static-site security headers
python3 scripts/check_governance.py

# 3. Run unit test suites
python3 -m unittest discover -s scripts -p "test_*.py" -v
```
