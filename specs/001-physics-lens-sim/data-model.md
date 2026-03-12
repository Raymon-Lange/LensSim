# Data Model: Physics Lens Simulation

**Phase**: 1 — Design
**Date**: 2026-03-10

All data lives in memory for the duration of a single session. There is no persistence layer. The structures below describe the in-script Python objects.

---

## LensConfig (constant dict — hardcoded at module level)

**Purpose**: Holds all experimental data and display configuration for one lens type.

| Field | Type | Description |
|-------|------|-------------|
| `L` | `list[float]` | Object-to-lens distances (cm) from the paper. One entry per measurement. |
| `F` | `list[float]` | Corresponding measured focal lengths (cm) from the paper. Same length as `L`. |
| `color` | `str` | Hex colour code used for scatter points and regression line for this lens. |
| `nominal_f` | `float` | Nominal focal length (cm) for reference. +10 cm, +5 cm, or −10 cm. |
| `image_nature_default` | `str` | Label shown before any student calculation is performed. |
| `ref_table` | `dict[int, float]` | Paper's published average F values keyed by L (40, 60, 80 cm). |

**Structure**:
```python
LENS_DATA: dict[str, LensConfig]
# Keys match RadioButtons labels exactly:
#   "Strong Positive (+100mm)"
#   "Weak Positive (+50mm)"
#   "Negative (-100mm)"
```

**Constraints**:
- `L` and `F` lists must have equal length (≥ 1 entry per L value; typically 3 measurements × 3 L values = 9 entries)
- `ref_table` must contain keys 40, 60, and 80
- Data is read-only at runtime — never mutated by user interaction

---

## RegressionResult (computed on lens selection)

**Purpose**: Holds the output of `scipy.stats.linregress` for the currently selected lens dataset.

| Field | Type | Description |
|-------|------|-------------|
| `slope` | `float` | Slope of the best-fit line through (1/L, F) points |
| `intercept` | `float` | Y-intercept of the best-fit line |
| `r_squared` | `float` | Coefficient of determination (R²) — `r_value²` from linregress |
| `std_err` | `float` | Standard error of the slope estimate |
| `x_line` | `np.ndarray` | Evenly spaced 1/L values spanning the dataset range for plotting the line |
| `y_line` | `np.ndarray` | Corresponding F values on the regression line |

**Lifecycle**: Created fresh whenever the active lens type changes. Not persisted between lens switches — recomputed each time.

**Validation**: If the selected lens has fewer than 2 data points, regression cannot be computed. This condition should not occur given correctly sourced paper data, but the implementation should guard against it and skip line-drawing if triggered.

---

## StudentMeasurement (computed on Calculate)

**Purpose**: Holds the result of the student's input and the computed focal length.

| Field | Type | Description |
|-------|------|-------------|
| `S` | `float` | Object-to-lens distance entered by student (cm). Must be > 0. |
| `S_prime` | `float` | Lens-to-screen distance entered by student (cm). Must be > 0. |
| `F_computed` | `float` | Focal length from thin lens formula: `1/f = 1/S + 1/S'` (cm) |
| `x_coord` | `float` | `1/S` — x-axis position for the student marker on the graph |
| `image_nature` | `str` | Dynamic label derived from `S` and `S'` and selected lens type |

**Lifecycle**: Created on each successful Calculate action. Replaced (not accumulated) on subsequent calculations. Cleared to `None` when the active lens type changes.

**Validation rules**:
- `S` and `S'` must be parseable as `float`
- Both must be strictly greater than zero
- A non-positive or non-numeric value for either field produces an error state — `StudentMeasurement` is not created

---

## AppState (mutable runtime state — module-level variables)

**Purpose**: Tracks what is currently selected and displayed, coordinating widget callbacks with graph updates.

| Field | Type | Description |
|-------|------|-------------|
| `active_lens` | `str \| None` | Key of the currently selected lens type in `LENS_DATA`. `None` until first radio selection if no default; or initialised to a default at startup. |
| `regression` | `RegressionResult \| None` | Current regression for `active_lens`. `None` if no lens selected. |
| `student_result` | `StudentMeasurement \| None` | Current student calculation. `None` until first successful Calculate. |
| `scatter_artists` | `dict[str, PathCollection]` | Maps lens label → matplotlib scatter `PathCollection` for alpha control. |
| `regression_line` | `Line2D \| None` | Current regression line artist. Removed and replaced on lens change. |
| `student_marker` | `PathCollection \| None` | Student result star marker. Removed and replaced on Calculate. Removed on lens change. |

**Note**: This is not a class — these are module-level variables maintained across callback invocations. The matplotlib event loop retains references to figure and axes objects; callbacks close over `AppState` variables.

---

## Relationships

```
LENS_DATA (3 entries, static)
    └── selected by → AppState.active_lens
                          ├── drives → RegressionResult (recomputed on change)
                          ├── drives → scatter_artists alpha (updated on change)
                          └── clears → StudentMeasurement (on change)

StudentMeasurement (computed on Calculate)
    └── plotted as → AppState.student_marker (single artist, replaced on recalculate)
```
