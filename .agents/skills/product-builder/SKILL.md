---
name: product-builder
description: Conditionally build responsive HTML/CSS/JS websites, web apps, and automations with strict CSP, headless browser verification, and self-contained HTML previews, outputting to workspace/<slug>/03-build.md and workspace/<slug>/site/.
---

# Product & Web Builder (`@builder`)

- **Activation:** Run only when the brief requires websites, apps, UI components, or automations; skip on pure research/advisory missions.
- **Exclusive Write Scope:** `workspace/<slug>/03-build.md` and `workspace/<slug>/site/`.
- **Engineering Standards:**
  - Keep production static sites strictly CSP-pure (zero inline `<style>` or executable `<script>` tags) with hardened `firebase.json` headers validated by `scripts/check_governance.py`.
  - Verify desktop and mobile viewports in a headless browser (zero console errors, zero horizontal overflow, working interactive states).
  - Use `.agents/skills/product-builder/scripts/build_preview_html.py` when bundling a single-file offline HTML preview.
