# Universal Research & Evidence Standards

- **Status:** CANONICAL (Read-Only to Agents)
- **Evidence Hierarchy:**
  1. **Tier 1 (Canonical):** Files inside `canon/` — cite inline as `[canon/filename.md]`.
  2. **Tier 2 (Primary External):** Official documentation, regulatory filings, vendor pricing/specs, and primary industry sources — cite with full URL and access date.
  3. **Tier 3 (Secondary / Estimates):** Industry commentary or modeled assumptions — label explicitly as `[Estimate]` or `[Assumption]` with reasoning.
- **Anti-Hallucination & Uncertainty Rules:**
  - Distinguish confirmed facts from inferences. If data is unavailable or behind a paywall, state `[Unverified — needs human input]` rather than guessing.
  - Every mission runs inside its own isolated folder `workspace/<mission-slug>/` so separate projects never contaminate one another or alter `canon/`.
