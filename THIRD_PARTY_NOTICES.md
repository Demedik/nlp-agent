# Third-Party Notices

This repository includes components and patterns adapted from open-source projects under the MIT License.

---

## 1. OpenAgentsControl (`darrenhinde/OpenAgentsControl`)

- **Upstream Repository**: https://github.com/darrenhinde/OpenAgentsControl
- **Components Adapted**:
  - `agents/context-scout.md` (adapted from `ContextScout` and `ExternalScout`)
  - `agents/coder-agent.md` (adapted from `CoderAgent` / `OpenCoder`)
  - `skills/tote-apply/` (adapted wave execution workflow with `coder-agent`)
  - `skills/add-context/` (adapted from `/add-context` and `.opencode/context/core/navigation.md` Minimal Viable Information architecture)
  - `registry.json`, `install.py`, and `install.sh` (adapted from OpenAgentsControl registry and installer layout)

```text
MIT License

Copyright (c) 2025 Darren Hinde

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 2. ASD-STE100 Skill (`danyuchn/asd-ste100-skill`)

- **Upstream Repository**: https://github.com/danyuchn/asd-ste100-skill
- **Components Included**: `skills/asd-ste100/` (see `skills/asd-ste100/LICENSE`)

```text
MIT License

Copyright (c) 2026 Dustin Yuchen Teng

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 3. Matt Pocock Skills — `grill-me` (`mattpocock/skills`)

- **Upstream Repository**: https://github.com/mattpocock/skills/tree/main/skills/productivity/grill-me
- **Components Adapted**:
  - `agents/tote-target-1.md` (adapted decision-tree grilling, codebase-first exploration, recommended answers, and `"Don't know"` deferral to Target 2 when task intake lacks sufficient information)
  - `agents/tote-target-2.md` (adapted decision-tree resolution of `"Don't know"` items using clues gathered by Operations)
  - `agents/tote-subagent.md` (adapted codebase-first decision-tree analysis and recommended-answer bubbling for child T.O.T.E. loops)
  - `agents/tote.md` and `skills/tote-spec/` (adapted T.O.T.E. Target 1 -> Operation Clues -> Target 2 grilling protocol)

```text
MIT License

Copyright (c) 2026 Matt Pocock

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```

---

## 4. OpenSpec (`Fission-AI/OpenSpec`)

- **Upstream Repository**: https://github.com/Fission-AI/OpenSpec
- **Patterns & Workflows Adapted**:
  - Change-scoped workspace layout (`./nlp-spec/changes/<task-id>/` separated from canonical `specs/` and `archive/`)
  - Delta specification structure (`## ADDED / MODIFIED / REMOVED / RENAMED Requirements`, `### Requirement:`, and `#### Scenario:` with `GIVEN`/`WHEN`/`THEN`) and deterministic spec validation (`skills/tote-finalize/scripts/nlp-sync.py`)
  - Spec-driven `explore` → plan → `apply` → `finalize`/merge/archive workflow patterns (`skills/nlp-explore/`, `skills/tote-spec/`, `skills/tote-apply/`, `skills/tote-finalize/`)

```text
MIT License

Copyright (c) 2025 FISSION AI INC

Permission is hereby granted, free of charge, to any person obtaining a copy
of this software and associated documentation files (the "Software"), to deal
in the Software without restriction, including without limitation the rights
to use, copy, modify, merge, publish, distribute, sublicense, and/or sell
copies of the Software, and to permit persons to whom the Software is
furnished to do so, subject to the following conditions:

The above copyright notice and this permission notice shall be included in all
copies or substantial portions of the Software.

THE SOFTWARE IS PROVIDED "AS IS", WITHOUT WARRANTY OF ANY KIND, EXPRESS OR
IMPLIED, INCLUDING BUT NOT LIMITED TO THE WARRANTIES OF MERCHANTABILITY,
FITNESS FOR A PARTICULAR PURPOSE AND NONINFRINGEMENT. IN NO EVENT SHALL THE
AUTHORS OR COPYRIGHT HOLDERS BE LIABLE FOR ANY CLAIM, DAMAGES OR OTHER
LIABILITY, WHETHER IN AN ACTION OF CONTRACT, TORT OR OTHERWISE, ARISING FROM,
OUT OF OR IN CONNECTION WITH THE SOFTWARE OR THE USE OR OTHER DEALINGS IN THE
SOFTWARE.
```
