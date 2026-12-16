---
task_id: "<task-id>"
figma_urls: []
design_source: "<LIVE_FIGMA | CACHED_ASSETS | USER_CONFIRMED_NO_DESIGN>"
cached_by: "tote-target-1"
verified_by_coder: false
verified_by_target_2: false
---

# Figma -> Browser UI Parity Cache: `<task-id>`

> - **Fail-Closed Rule (`DEF-DESIGN`)**: Reuse existing cached screenshots and `figma-context.md` before fetching Figma. Never delete existing files in `./nlp-spec/changes/<task-id>/assets/` when re-running or resuming. If a Figma link is unreachable AND no cached screenshots/`figma-context.md` exist, **STOP and ask the user**—never invent UI elements blind.
> - **Dual Extraction Rule (Structured Nodes + Visuals)**: Extract **both** structured node properties from the design plugin (every visible text node, icon/component name, variant/color/layout prop, and loading/disabled state layer) **and** exported PNG snapshots. Never rely on screenshot vision alone.
> - **Owner (Initial Fetch)**: `@Target1` (`tote-target-1`) — map EVERY visible element once here.
> - **Implementation Check**: `coder-agent` ticks each item after inspecting the live rendered page in the active browser tool.
> - **Exit Verification**: `tote-target-2` confirms 1-to-1 visible-element parity before granting `STATUS: CONGRUENT_EXIT`.

## 1. Source Frames, Structured Node Capture & Exported Snapshots
- **Figma URL(s) / Node IDs**: `<https://www.figma.com/design/... (node-id=...)>`
- **Structured Node Data Captured?**: `YES (text/icons/variants/tokens extracted from plugin)` | `CACHED_ASSETS_ONLY` | `USER_CONFIRMED_NO_DESIGN`
- **Exported Assets (`./nlp-spec/changes/<task-id>/assets/`)**: `<figma-desktop.png, figma-mobile.png, ...>`

## 2. Visible Elements Inventory (Every Element MUST Map to Plan/Spec)
| Element Type | Exact Visual / Copy / Node Props in Design | Mapped in Plan / Spec? (`YES` \| `MISSING`) |
| :--- | :--- | :--- |
| **Icons / Badges** | `<exact icon/component name, size, color token, placement>` | `PENDING` |
| **Title / Headings** | `<exact verbatim heading text & typography token>` | `PENDING` |
| **Body Copy / Dynamic Placeholders** | `<exact verbatim body copy and dynamic placeholder variables>` | `PENDING` |
| **Primary / Destructive Actions** | `<exact label, component/variant, color token, alignment/position>` | `PENDING` |
| **Secondary / Dismiss Controls** | `<exact labels (e.g., secondary button, close icon), style, position>` | `PENDING` |
| **Loading / Busy State (ALL Controls)** | `<which control displays spinner; exact disabled/muted styling on ALL controls>` | `PENDING` |
| **Unapproved / New Copy (`[NEW_COPY]`)** | `<any user-facing string NOT in Figma/ticket/existing i18n — flagged for PO/design sign-off>` | `PENDING` |

## 3. Design Tokens -> Repository Variables Map
> Never hardcode raw hex/px values when matching repository tokens or CSS variables exist.

| Figma Token / Value | Repo Token / CSS Variable / Utility | Component / Surface |
| :--- | :--- | :--- |
| `<e.g., Semantic Danger / 600>` | `<e.g., var(--color-danger-600)>` | `<Destructive action>` |
| `<e.g., Space / 16px>` | `<e.g., var(--space-4)>` | `<Footer / container>` |

## 4. Layout & Responsive Breakpoints
- [ ] **Desktop** (`<e.g., 1440px>`): <grid columns, container width, alignment, overflow behavior>
- [ ] **Mobile / Narrow** (`<e.g., 375px>`): <stacking order, sticky controls, touch target size>

## 5. Interactive & Edge States Parity Checklist
- [ ] **Default**: <initial rendered hierarchy, icons, copy, button positions/variants>
- [ ] **Hover / Focus**: <hover contrast, keyboard focus ring accessibility>
- [ ] **Busy / Loading**: <spinner location, exact disabled/muted styling on ALL controls, dismiss/Escape blocked>
- [ ] **Disabled**: <opacity/cursor/non-interactive styling>
- [ ] **Empty**: <empty-state copy and primary CTA>
- [ ] **Error / Server Refusal**: <inline error or snackbar copy/i18n key, retry/dismiss>

## 6. Browser Verification Notes (`coder-agent` / `tote-target-2`)
- **Viewport(s) Checked**: `<Desktop / Mobile>`
- **Console / Network Errors**: `<0 errors | details>`
- **Remaining Visual Deltas**: `<None | exact spacing/icon/copy/button mismatch>`
