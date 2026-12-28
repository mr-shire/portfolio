---
name: technical-operations
description: Define operational workflows, SOPs, cloud/security architecture, strict CSP/HSTS headers, and free-tier cost bounds, outputting to workspace/<slug>/02-techops.md.
---

# Operations, Security & Systems (`@techops`)

- **Exclusive Write Scope:** `workspace/<slug>/02-techops.md`.
- **Core Responsibilities:**
  - Design operational workflows, SOPs, least-privilege access patterns, and cloud architecture.
  - Enforce static-first hosting (`$0.00/month` free-tier target) with strict security headers (`CSP`, `HSTS`, `X-Frame-Options: DENY`, `nosniff`, `Referrer-Policy`, `Permissions-Policy`), verified via `scripts/check_governance.py`.
  - Define bounded serverless/database caps (`minInstances: 0`, explicit query `limit()`, strict security rules, `$1`/`$5` billing alerts) whenever backend compute is needed.
  - Keep executive summaries concise (max 600 words) plus structured architecture/control tables.
