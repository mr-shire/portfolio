# Hard Operational Guardrails (`GUARDRAILS.md`)

All agents (`@manager`, `@strategy`, `@techops`, `@builder`, `@critic`) and delegated subagents must enforce these non-negotiable constraints on every mission.

---

## 1. Zero Secret & Credential Writes
- **Never write, echo, log, or commit secrets:** Never store API keys, OAuth tokens, PATs, passwords, private keys, service-account JSONs, `.env` secrets, or bearer tokens in any repository file, workspace output, static site asset, or Git commit history.
- **Environment-only secrets:** Any runtime token or key must be read strictly from environment variables or a managed secret store.
- **Mechanical enforcement:** Blocked locally by `scripts/hooks/guard.py` (`PreToolUse`), `.gitignore`, `.pre-commit-config.yaml`, and scanned continuously in GitHub Actions via `.github/workflows/secret-scan.yml` (Gitleaks).

## 2. Canonical Rule Immutability (`canon/`)
- **`canon/` is strictly READ-ONLY to all agents** (`[canon/01-principles.md]`, `[canon/02-research-standards.md]`).
- Never edit, append to, overwrite, rename, delete, or chmod files in `canon/`. Log newly verified cross-mission facts in `lessons/index.md` instead.
- Mechanically blocked locally by `scripts/hooks/guard.py` and verified on every pull request by `.github/workflows/ci.yml`.

## 3. Workspace Isolation & Exclusive File Ownership
- Every mission executes inside its own isolated `workspace/<slug>/` folder.
- Exclusive write scopes:
  - `@manager`: `00-brief.md`, `executive-summary.md`, `lessons/index.md`
  - `@strategy`: `01-strategy-comms.md`
  - `@techops`: `02-techops.md`
  - `@builder` *(conditional)*: `03-build.md`, `site/`
  - `@critic`: `04-critic-audit.md`

## 4. Evidence Integrity — No Fabricated URLs or Unlabeled Estimates
Per `[canon/02-research-standards.md]`:
- Every Tier 2 external claim cites a verified primary URL and access date.
- Every modeled figure, projection, or price assumption is tagged `[Estimate]` or `[Assumption]`.
- Unresolved missing data after `max_retries = 1` is tagged `[Unverified — needs human input]`.

## 5. Hard-Blocker Pause Boundaries
Pause strictly for explicit human principal approval before:
- Any external financial spend or paid cloud/API provisioning.
- Live production deployments (e.g., `firebase deploy`) or irreversible external publications.
- Cross-model `@critic` unavailability or quota exhaustion (never silently skip or substitute models).
- Any unresolved `HIGH` security or policy defect.

## 6. Quota Hygiene
1. **Adaptive effort tiers:** `Medium` routine, `High` strategy/architecture/builds, `xhigh` only for complex security hardening or final client deliverables.
2. **Fast-Path Triage:** Keep small edits, quick lookups, and drafts in single-agent mode; keep peer `@mention` wake-ups off during full missions.
3. **Fresh-context text-only `@critic`:** Never flip providers mid-thread; send only compact text briefs and diffs to the auditor.

## 7. Static-First Hosting & Free-Tier Cloud Bounds (`$0.00/month` Target)
- Prefer static hosting with compact assets and hardened security headers (`CSP`, `HSTS`, `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy`, `Permissions-Policy`), verified automatically by `scripts/check_governance.py`.
- Avoid backend compute whenever static hosting suffices. When serverless functions or databases are required, enforce `minInstances: 0`, low `maxInstances` caps, explicit query `limit()`, strict security rules, and low-threshold (`$1` / `$5`) billing alerts.
