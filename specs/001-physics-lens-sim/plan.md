# Implementation Plan: Physics Lens Simulation — Interactive Data Visualization

**Branch**: `001-physics-lens-sim` | **Date**: 2026-03-10 | **Spec**: [spec.md](./spec.md)
**Input**: Feature specification from `/specs/001-physics-lens-sim/spec.md`

---

## Summary

Build a single-file Python desktop simulation (`simulation.py`) that visualises lens characteristics data from Fitri et al. (2024) using an interactive matplotlib figure. The figure is divided into three panels: a left control panel (radio buttons, text inputs, button), a center scatter plot with dynamic regression overlay and student marker, and a right text-based results panel. All experimental data is hardcoded. No external services, no persistence, no web stack.

---

## Technical Context

**Language/Version**: Python 3.8+
**Primary Dependencies**: matplotlib ≥ 3.5 (rendering, layout, widgets), numpy (array math, polyfit), scipy ≥ 1.7 (linregress for R² and standard error)
**Storage**: N/A — no persistence; all experimental data hardcoded in-script
**Testing**: Manual visual smoke test for full UI; pytest for pure calculation functions (`focal_length`, `image_nature_label`, regression values)
**Target Platform**: Desktop (Linux / macOS / Windows) with Python 3.8+ and pip-installed dependencies
**Project Type**: Single-file desktop simulation
**Performance Goals**: Widget interactions (lens select, Calculate) update the figure in under 1 second on typical university hardware
**Constraints**: Single script (`simulation.py`); no Tkinter; no web framework; no internet access required at runtime
**Scale/Scope**: Single user, single session — no concurrency, no shared state

---

## Constitution Check

*The project constitution (`constitution.md`) contains an unfilled template with no enforced principles. No gates apply to this feature.*

**Post-design re-check**: No violations found. Single-file structure, no unnecessary abstractions, no external service dependencies.

---

## Project Structure

### Documentation (this feature)

```text
specs/001-physics-lens-sim/
├── plan.md              # This file
├── research.md          # Phase 0 — architecture decisions
├── data-model.md        # Phase 1 — in-memory data structures
├── quickstart.md        # Phase 1 — setup and run guide
└── tasks.md             # Phase 2 output (/speckit.tasks — not created here)
```

### Source Code (repository root)

```text
simulation.py            # Single entry point — full simulation
requirements.txt         # Pin matplotlib, numpy, scipy versions
tests/
└── test_calculations.py # Unit tests for focal length math, image nature logic
```

**Structure Decision**: Single-file layout matching the user's explicit requirement (`python simulation.py`). A `tests/` directory is added for the pure-function calculation logic (focal length formula, image nature classification, regression computation), which can be unit-tested independently of the matplotlib UI. No `src/` nesting — the file lives at the repo root for direct invocation.

---

## Complexity Tracking

*No constitution violations. Table omitted.*
