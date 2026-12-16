# Conditional UI & Visual Design Checklist (`DEF-DESIGN`)

Load this checklist **only** for tasks that modify UI components, interactive views, or reference Figma/design assets. Skip completely for backend, CLI, compiler, library, or data-pipeline tasks.

---

## 1. Fail-Closed Design Extraction (`DEF-DESIGN`)
1. **Reuse Cached Assets First**: Check `./nlp-spec/changes/<task-id>/assets/figma-context.md` and existing exported PNGs before calling the design plugin. **Never delete** existing screenshots or `figma-context.md` on resume or re-run.
2. **Dual Extraction (Structured Node Data + Exported Screenshots) with Pre-Context Pruning**:
   - Do not rely on screenshot vision alone. Query the design plugin for **structured node properties** (verbatim text nodes, icon/component names, variant/color/layout props, design tokens, and interactive/disabled/busy state layers) AND export frame screenshots into `./nlp-spec/changes/<task-id>/assets/`.
   - **Prune *Before* LLM Context (Never Dump Raw JSON into Context)**:
     1. **At tool-call time**: Always pass targeted `nodeId` / `depth` / compact query parameters supported by your Figma MCP/plugin—never fetch an entire page root unfiltered.
     2. **Deterministic pre-context CLI pruning**: Whenever Figma data is exported as raw JSON (via CLI, REST API, or saved file such as `./nlp-spec/changes/<task-id>/assets/raw-figma.json`), **DO NOT `read` the raw JSON into model context**. Run the deterministic pruner first to strip vector geometry (`fillGeometry`, `strokeGeometry`, `vectorPaths`) and hidden/invisible subtrees outside the LLM:
        ```bash
        python3 -I skills/tote-spec/scripts/figma-prune.py --input ./nlp-spec/changes/<task-id>/assets/raw-figma.json --node-id <node-id> --format markdown
        ```
   - Map every visible design element 1-to-1 in `figma-context.md` Section 2 (`Visible Elements Inventory`) against the plan/spec.
3. **Fail-Closed Rule**: If a design URL is present, the design plugin is unreachable, and no cached `figma-context.md` / screenshots exist, **STOP immediately** (`NEEDS_T1_GRILLING` / `NEEDS_USER_DECISION`) and ask the user to restore access, drop screenshots into `./nlp-spec/changes/<task-id>/assets/`, or explicitly approve proceeding without visuals. Never invent UI copy, icons, or styling blind.
4. **Unapproved Copy**: Tag user-facing copy not sourced from design files, requirements, or existing i18n keys as `[NEW_COPY — needs PO/design sign-off]`.
5. **Copy-to-Template Table (Conditional / Dynamic Copy)**: Whenever user-facing copy varies by role, entity, count, or state (for example, group/role attribution vs. self-actor copy, singular vs. plural, or create vs. edit), include a **Copy-to-Template Table** in `task.md` §4 (or `figma-context.md`) mapping every copy variant to:
   - **Copy Variant** (exact rendered string or pattern)
   - **Template / i18n Key** (exact key or template location, plus build-time registration markers if applicable)
   - **Selecting Value / Condition** (exact field/expression that selects this variant)
   - **Fallback** (what renders when the selecting value is null/empty)

---

## 2. Interactive UI Verification (When Applicable)
- **Visual & Reactive Isolation**: When reusing reactive UI state or CSS classes, confirm sibling controls do not change state or appearance unintentionally.
- **Interactive Busy & Dismiss Guards**: For async UI actions, specify which controls disable/show progress, prevent duplicate submission, define keyboard/overlay dismissal behavior while in flight, and match sibling error/retry UX.
- **Live Browser Parity (DOM/Computed-Style + Visual)**: During implementation and `CODE` review, verify rendered DOM structure, ARIA/disabled attributes, verbatim text nodes, `getComputedStyle()` / bounding-box tokens, console cleanliness, responsive breakpoints, and interactive/error states in the active browser tool against `figma-context.md`—never rely on screenshot inspection alone.
