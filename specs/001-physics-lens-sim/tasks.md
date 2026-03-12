# Tasks: Physics Lens Simulation — Interactive Data Visualization

**Input**: Design documents from `/specs/001-physics-lens-sim/`
**Prerequisites**: plan.md ✓, spec.md ✓, research.md ✓, data-model.md ✓, quickstart.md ✓

**Organization**: Tasks are grouped by user story to enable independent implementation and testing.

## Format: `[ID] [P?] [Story] Description`

- **[P]**: Can run in parallel (independent logic, no blocking dependency on concurrent task)
- **[Story]**: User story this task belongs to (US1, US2, US3)
- All implementation lives in `simulation.py` unless otherwise noted

---

## Phase 1: Setup

**Purpose**: Create the project skeleton and dependency declarations

- [x] T001 Create `requirements.txt` with pinned minimum versions: `matplotlib>=3.5.0`, `numpy>=1.21.0`, `scipy>=1.7.0`
- [x] T002 Create `simulation.py` with imports (`matplotlib`, `numpy`, `scipy.stats`), module-level docstring identifying the simulation, and a `if __name__ == "__main__":` main guard that opens the interactive figure
- [x] T003 [P] Create `tests/test_calculations.py` with test file skeleton: imports, empty test stubs for `test_focal_length`, `test_image_nature_label`, `test_compute_regression`

---

## Phase 2: Foundational (Blocking Prerequisites)

**Purpose**: Hardcoded data, pure calculation functions, and module-level state — everything user story phases depend on.

**⚠ CRITICAL**: All user story work is blocked until this phase is complete.
**⚠ DATA PREREQUISITE (T004)**: The `F` lists and `ref_table` values in `LENS_DATA` must be populated from Fitri et al. (2024). Source the paper's tabular data before implementing T004. Placeholder zeros will cause incorrect regression and graph output.

- [x] T004 Hardcode `LENS_DATA` dict in `simulation.py`: three lens keys (`"Strong Positive (+100mm)"`, `"Weak Positive (+50mm)"`, `"Negative (-100mm)"`) each with `L` (list of object distances in cm), `F` (list of measured focal lengths in cm from paper), `color` (hex string), `nominal_f` (float, cm), `image_nature_default` (str), and `ref_table` (dict keyed by 40/60/80 mapping to paper's avg F values). Populate L/F from Fitri et al. (2024).
- [x] T005 [P] Implement `focal_length(S: float, S_prime: float) -> float` in `simulation.py`: computes `1 / (1/S + 1/S_prime)` using the thin lens formula. No validation in this function — pure math only.
- [x] T006 [P] Implement `image_nature_label(lens_key: str, S: float, S_prime: float) -> str` in `simulation.py`: returns `"Virtual | Upright | Reduced"` for negative lens, `"Real | Inverted | Magnified"` when `S_prime > S`, `"Real | Inverted | Reduced"` otherwise (including when `S_prime == S`).
- [x] T007 [P] Implement `compute_regression(L_arr, F_arr) -> dict` in `simulation.py`: calls `scipy.stats.linregress(1/L_arr, F_arr)`, returns dict with keys `slope`, `intercept`, `r_squared` (`r_value**2`), `std_err`, `x_line` (50-point linspace over 1/L range), `y_line` (corresponding regression values).
- [x] T008 Declare `AppState` module-level variables in `simulation.py`: `active_lens = None`, `regression = None`, `student_result = None`, `scatter_artists = {}`, `regression_line = None`, `student_marker = None`. Add a brief inline comment on each variable's purpose.
- [x] T009 [P] Fill unit tests in `tests/test_calculations.py`: test `focal_length` with known S/S' pairs (e.g., S=20, S'=20 → f=10), test `image_nature_label` for all three branches, test `compute_regression` against a manually computed R² for a small known dataset. Run with `pytest tests/test_calculations.py` and confirm all pass.

**Checkpoint**: Foundation complete — pure functions tested, data loaded, state variables declared. User story phases can now begin.

---

## Phase 3: User Story 1 — Explore Experimental Lens Data (Priority: P1) 🎯 MVP

**Goal**: Student opens simulation, sees all three lens datasets plotted, selects a lens, and gets a live regression line, R² annotation, and results panel with stats and reference table.

**Independent Test**: Launch `python simulation.py`. Without entering any values in the inputs, click through all three radio buttons. Each click must (a) highlight the selected dataset at full opacity while fading the other two, (b) draw a regression line with equation and R² on the graph, (c) update the right panel with the R², SE, image nature default, and the reference table for that lens.

- [x] T010 [US1] Build the three-column figure layout in `simulation.py` using `matplotlib.gridspec.GridSpec` with `width_ratios=[0.22, 0.50, 0.28]`. Create the center `Axes` (`ax_graph`) for scatter/regression and the right `Axes` (`ax_results`) with `axis('off')` for the text results panel. Set overall figure size to 14×7 inches.
- [x] T011 [US1] Plot all three lens datasets as color-coded scatter series on `ax_graph` in `simulation.py`: for each key in `LENS_DATA`, call `ax_graph.scatter(1/np.array(L), F, color=..., label=..., s=60, alpha=1.0, zorder=2)` and store the returned `PathCollection` in `AppState.scatter_artists[lens_key]`. All three are shown at full opacity before any selection is made.
- [x] T012 [US1] Add graph formatting to `simulation.py`: x-axis label `"1/L (cm⁻¹)"`, y-axis label `"Focal Length F (cm)"`, title `"Fitri et al. (2024) — Lens Characteristics"`, legend (lower right), grid with low alpha. Store y-axis bounds derived from all F data for use as reference when auto-scaling.
- [x] T013 [US1] Add `RadioButtons` widget to the left control panel in `simulation.py`: create `ax_radio` via `fig.add_axes([0.02, 0.55, 0.17, 0.35])`, instantiate `RadioButtons(ax_radio, list(LENS_DATA.keys()), active=None)`, label the panel with `ax_radio.set_title("Lens Type", ...)`.
- [x] T014 [US1] Implement `on_lens_change(label)` callback in `simulation.py`: (1) set `AppState.active_lens = label`; (2) update `scatter_artists` alpha — selected lens: `alpha=1.0, zorder=3`; others: `alpha=0.2, zorder=1`; (3) remove previous `AppState.regression_line` if present; (4) call `compute_regression()` on selected lens data, draw new `Line2D` via `ax_graph.plot(x_line, y_line, ...)`, annotate with equation and R²; (5) remove `AppState.student_marker` if present and reset to `None`; (6) clear `AppState.student_result`; (7) call `update_results_panel()` to refresh text; (8) call `fig.canvas.draw_idle()`.
- [x] T015 [US1] Implement `update_results_panel()` in `simulation.py`: clears `ax_results`, renders formatted text with `ax_results.text(...)` at fixed y-positions for: selected lens name, R² value, SE value, image nature label (from `AppState.student_result` if present, else `image_nature_default`), computed F (if student result present, else placeholder `"—"`), and reference table (L=40/60/80 and avg F from `LENS_DATA[active_lens]["ref_table"]`). Uses monospaced font for the table rows.
- [x] T016 [US1] Wire `RadioButtons.on_clicked(on_lens_change)` in `simulation.py`. Verify full US1 flow manually: launch simulation, click each radio button, confirm graph and panel update correctly per the US1 independent test criteria above.

**Checkpoint**: User Story 1 fully functional. Students can explore all lens data and regression statistics interactively.

---

## Phase 4: User Story 2 — Calculate and Compare Student's Own Measurement (Priority: P2)

**Goal**: Student enters S and S', clicks Calculate, sees computed focal length in the results panel and a red star marker on the graph at the correct (1/L, F) coordinate.

**Independent Test**: With US1 functional, select any lens type. Enter S=40, S'=13.33 (expected f ≈ 10 cm for Strong Positive). Click Calculate. Verify: (a) red star appears at approximately (0.025, 10) on graph, (b) results panel shows computed F ≈ 10 cm, (c) image nature label updates dynamically. Then enter S=0 and click Calculate — verify error message appears and no marker is plotted.

- [x] T017 [US2] Add S and S' `TextBox` widgets to the left control panel in `simulation.py`: create `ax_s` at `fig.add_axes([0.02, 0.42, 0.17, 0.06])` and `ax_sp` at `fig.add_axes([0.02, 0.32, 0.17, 0.06])`. Instantiate `TextBox(ax_s, "S (cm)", initial="")` and `TextBox(ax_sp, "S' (cm)", initial="")`. Store both as module-level variables (prevent garbage collection).
- [x] T018 [US2] Add `Button` widget to the left control panel in `simulation.py`: create `ax_btn` at `fig.add_axes([0.04, 0.20, 0.13, 0.07])`, instantiate `Button(ax_btn, "Calculate")` with a distinct background color. Store as module-level variable.
- [x] T019 [US2] Implement `on_calculate(event)` callback in `simulation.py` — validation layer: (1) if `AppState.active_lens is None`, call `update_results_panel(error="Please select a lens type first.")` and return; (2) attempt `float()` parse of both TextBox values; (3) if parse fails or either value ≤ 0, call `update_results_panel(error="S and S' must be positive numbers.")` and return; (4) if valid, compute `F = focal_length(S, S_prime)` and build a `StudentMeasurement`-equivalent local dict with `S`, `S_prime`, `F_computed`, `x_coord=1/S`, `image_nature=image_nature_label(active_lens, S, S_prime)`; store in `AppState.student_result`.
- [x] T020 [US2] In `on_calculate()` — marker and results update in `simulation.py`: (1) remove `AppState.student_marker` if it exists; (2) plot new red star via `ax_graph.scatter([x_coord], [F_computed], marker='*', s=350, color='red', zorder=5, label='Your result')`; store in `AppState.student_marker`; (3) call `update_results_panel()` to refresh all panel text including computed F and dynamic image nature label; (4) call `fig.canvas.draw_idle()`.
- [x] T021 [US2] Update `update_results_panel()` in `simulation.py` to accept an optional `error: str = None` parameter: when `error` is not None, render the error string in red text in the results panel and skip all computed-value rendering. Ensure panel is cleared before rendering either normal content or error.
- [x] T022 [US2] Wire `Button.on_clicked(on_calculate)` in `simulation.py`. Verify full US2 flow manually per the US2 independent test criteria above. Confirm graph auto-scales (via `ax_graph.relim()` + `ax_graph.autoscale_view()`) to keep outlier student markers visible, and that switching lens types after a calculation clears the star marker.

**Checkpoint**: User Stories 1 and 2 fully functional. Students can explore data and compare their own measurements.

---

## Phase 5: User Story 3 — Understand Image Formation Properties (Priority: P3)

**Goal**: The image nature label in the results panel shows the correct general label on lens selection, and updates dynamically (Magnified vs Reduced) after the student clicks Calculate.

**Independent Test**: (a) Select "Strong Positive (+100mm)" — results panel shows default label `"Real | Inverted (object beyond f)"`. (b) Enter S=20, S'=30 (S' > S) and click Calculate — label updates to `"Real | Inverted | Magnified"`. (c) Enter S=30, S'=20 (S' < S) and click Calculate — label updates to `"Real | Inverted | Reduced"`. (d) Select "Negative (-100mm)" — label always reads `"Virtual | Upright | Reduced"` regardless of inputs.

- [x] T023 [US3] Verify `on_lens_change()` in `simulation.py` correctly passes `image_nature_default` from `LENS_DATA[label]` to `update_results_panel()` when no student result exists. Confirm the panel shows the default string for each lens type at selection time (before any calculation).
- [x] T024 [US3] Verify `on_calculate()` in `simulation.py` correctly calls `image_nature_label(active_lens, S, S_prime)` and stores the result in `AppState.student_result`, and that `update_results_panel()` renders this dynamic label (not the default) after a successful calculation.
- [x] T025 [US3] Manually verify all three US3 acceptance scenarios in `simulation.py` as listed in the independent test above. Confirm lens switch after a calculation resets the displayed label back to the default for the newly selected lens.

**Checkpoint**: All three user stories are independently functional and correctly integrated.

---

## Phase 6: Polish & Cross-Cutting Concerns

**Purpose**: Visual consistency, validation against all success criteria, and final delivery check.

- [x] T026 Visual polish pass on `simulation.py`: ensure consistent font sizes (title 13pt, axis labels 11pt, panel text 10pt), adequate padding between left panel widgets using `fig.subplots_adjust()`, colour palette is visually distinct for all three lens series (verified against SC-003), regression line colour matches the selected lens scatter colour, and the figure title is readable.
- [x] T027 Run `quickstart.md` validation end-to-end: install from `requirements.txt` into a clean environment, run `python simulation.py`, complete the full student measurement flow (select lens → enter S/S' → click Calculate → read result) and time the workflow. Must complete in under 2 minutes (SC-008). Confirm all success criteria SC-001 through SC-008 are satisfied.
- [x] T028 [P] Final edge-case verification in running simulation: (a) enter non-numeric text in S — confirm friendly error; (b) enter negative number in S' — confirm friendly error; (c) click Calculate before selecting a lens — confirm prompt; (d) enter extreme values (S=1000, S'=1000) — confirm marker visible and axes legible; (e) run `pytest tests/test_calculations.py` and confirm all tests pass.

---

## Dependencies & Execution Order

### Phase Dependencies

- **Setup (Phase 1)**: No dependencies — start immediately
- **Foundational (Phase 2)**: Depends on Phase 1 completion — **BLOCKS all user stories**
- **US1 (Phase 3)**: Depends on Phase 2 completion — no dependency on US2 or US3
- **US2 (Phase 4)**: Depends on Phase 2 completion — builds on US1 graph/panel scaffold but independently testable
- **US3 (Phase 5)**: Depends on Phase 2 completion — scaffolded by US1 and US2 implementations; T023-T025 are verification tasks more than new code
- **Polish (Phase 6)**: Depends on all story phases complete

### User Story Dependencies

- **US1 (P1)**: Can start immediately after Phase 2 — no story dependencies
- **US2 (P2)**: Can start after Phase 2 — logically extends US1's figure and panel but does not require US1 to be complete (builds on the same scaffold)
- **US3 (P3)**: Primarily verification of logic already written in T006, T014, T019, T024 — can be validated after US1 and US2 are complete

### Within Each Phase

- T010 (figure layout) must precede T011, T012, T013, T014, T015, T016 within Phase 3
- T013 (RadioButtons) can be done in parallel with T011, T012 within Phase 3
- T017 and T018 (TextBox + Button) can be done in parallel within Phase 4
- T019 must precede T020 and T021 within Phase 4

### Parallel Opportunities

- T003 (test skeleton) runs in parallel with T002 (simulation.py skeleton) in Phase 1
- T005, T006, T007 (pure functions) run in parallel in Phase 2 — independent logical sections
- T009 (unit tests) runs in parallel with T008 (AppState vars) in Phase 2
- T011, T012, T013 run in parallel within Phase 3 — different axes/formatting concerns
- T017, T018 run in parallel within Phase 4 — different widget axes

---

## Parallel Example: Phase 2 (Foundational)

```
# Start simultaneously after T001, T002, T003:
Task T005: "Implement focal_length() in simulation.py"
Task T006: "Implement image_nature_label() in simulation.py"
Task T007: "Implement compute_regression() in simulation.py"
Task T008: "Declare AppState variables in simulation.py"
Task T009: "Fill unit tests in tests/test_calculations.py"

# Then: T004 (LENS_DATA hardcode — needs paper data sourced first)
```

## Parallel Example: Phase 3 (US1)

```
# After T010 (layout):
Task T011: "Plot all three scatter datasets on ax_graph"
Task T012: "Add graph labels, legend, grid"
Task T013: "Add RadioButtons widget to left panel"

# Then sequentially: T014 → T015 → T016
```

---

## Implementation Strategy

### MVP First (User Story 1 Only)

1. Complete Phase 1: Setup
2. Complete Phase 2: Foundational — **source Fitri et al. (2024) data for T004 first**
3. Complete Phase 3: User Story 1 (T010–T016)
4. **STOP and VALIDATE**: Launch simulation, click all three lens radio buttons, verify graph and results panel update correctly
5. Deliverable: A fully working read-only visualization of the paper's experimental data

### Incremental Delivery

1. Setup + Foundational → all pure functions tested, data loaded
2. US1 complete → interactive lens exploration MVP — demo to students
3. US2 complete → students can enter and compare their own measurements
4. US3 complete + Polish → dynamic image nature label, full visual polish
5. Each phase adds independent value without breaking previous functionality

### Single-Developer Strategy

Since this is a single-file project, work sequentially through phases rather than in parallel. The [P] markers indicate tasks that are logically independent and can be written in any order within their phase without risk of conflicts.

---

## Notes

- All implementation is in `simulation.py` — coordinate tasks carefully to avoid rewriting the same function twice
- Keep all matplotlib artist references (scatter_artists, regression_line, student_marker) as module-level variables — if they go out of scope, widgets become unresponsive
- `fig.canvas.draw_idle()` is preferred over `fig.canvas.draw()` for widget callbacks to avoid event loop conflicts
- **T004 is the critical path bottleneck** — if Fitri et al. (2024) paper data is not available, substitute realistic placeholder values and flag clearly with `# TODO: Replace with paper data` comments
- Commit after each checkpoint (end of Phase 2, end of each US phase)
