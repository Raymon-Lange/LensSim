# Research: Physics Lens Simulation

**Phase**: 0 — Architecture Decisions
**Date**: 2026-03-10
**Resolves**: All technical unknowns from `plan.md` Technical Context

---

## 1. Figure Layout Architecture

**Decision**: `matplotlib.figure.Figure` + `matplotlib.gridspec.GridSpec` with 3 columns.

- Column 0 (width ratio ~0.22): Control panel — hosts widget `Axes` objects (RadioButtons, TextBox, Button)
- Column 1 (width ratio ~0.50): Center scatter/regression `Axes`
- Column 2 (width ratio ~0.28): Results text panel — a plain `Axes` with `axis('off')` and positioned `ax.text()` calls

**Rationale**: `GridSpec` with `width_ratios` gives precise column sizing without manual pixel math. Widget axes in the left column are created with `fig.add_axes([left, bottom, width, height])` for fine-grained vertical positioning of each widget. The right panel uses a single text-bearing `Axes` rather than a `matplotlib.widgets.TextBox` (which is for input, not display).

**Alternatives considered**:
- `plt.subplot_mosaic` — more readable API but `add_axes` still needed for widgets; no benefit here
- Tkinter embedding — explicitly excluded by spec (FR-002, Assumptions)
- `GridSpecFromSubplotSpec` — unnecessary complexity for a 3-column layout

---

## 2. Widget Implementation

**Decision**: Use `matplotlib.widgets` exclusively.

| Widget | Class | Notes |
|--------|-------|-------|
| Lens selector | `RadioButtons` | Rendered in its own `Axes`; callback triggers `on_lens_change()` |
| S input | `TextBox` | `initial` value = `""`, `label` drawn above via `ax.set_title()` |
| S' input | `TextBox` | Same pattern as S input |
| Calculate | `Button` | Callback triggers `on_calculate()` |

**TextBox caveats**:
- `TextBox` requires the user to click the box to focus before typing. This is standard matplotlib behaviour.
- `TextBox.on_submit` fires on Enter key; `Button` callback is the primary trigger for `on_calculate()` to avoid requiring Enter + click.
- Both `TextBox` instances must be kept in module-level variables (not garbage-collected) to remain interactive.

**Rationale**: All widgets are available in `matplotlib.widgets` ≥ 3.5 with no additional dependencies. `RadioButtons` natively supports a default-selected option at init.

---

## 3. Linear Regression & Statistics

**Decision**: `scipy.stats.linregress` for all regression computations.

```
slope, intercept, r_value, p_value, std_err = scipy.stats.linregress(x, y)
r_squared = r_value ** 2
standard_error = std_err   # SE of the slope estimate
```

**x**: array of `1/L` values (cm⁻¹) for the selected lens dataset
**y**: array of computed `F` values (cm) for the selected lens dataset

**Annotation format** on graph:
```
y = {slope:.4f}x + {intercept:.4f}
R² = {r_squared:.4f}
```

**Rationale**: `linregress` returns R² (via `r_value²`) and `std_err` (SE of slope) in a single call — exactly matching FR-013 requirements. `numpy.polyfit` was considered but does not return `std_err` directly.

**Alternatives considered**:
- `numpy.polyfit` — no built-in SE; would require manual computation via residuals
- `sklearn.linear_model.LinearRegression` — unnecessary dependency for a 1D regression

---

## 4. Dataset Dimming Approach

**Decision**: Control `alpha` on `PathCollection` objects returned by `ax.scatter()`.

At startup, all three scatter series are plotted. On lens selection change:
1. Set `alpha=1.0`, `zorder=3` on the selected lens's `PathCollection`
2. Set `alpha=0.2`, `zorder=1` on the other two `PathCollection` objects
3. Call `fig.canvas.draw_idle()` to repaint

**Rationale**: `PathCollection.set_alpha()` is a direct, zero-replot operation. It avoids clearing and replotting all data on every lens switch, which keeps interaction snappy (< 1 second). `draw_idle()` is preferred over `draw()` to batch redraws with the event loop.

**Regression line management**: Store the regression `Line2D` object in a module-level variable. On lens change, call `line.remove()` and replot via `ax.plot()` through the new regression data.

**Student marker management**: Store the marker `PathCollection` (from `ax.scatter(...)` with `marker='*'`, `s=300`, `color='red'`) in a module-level variable. On lens change, call `marker_artist.remove()` and reset to `None`.

---

## 5. Image Nature Label Logic

**Decision**: Derive label at calculate-time from the ratio `S' / S`.

```python
def image_nature_label(lens_type, S, S_prime):
    if lens_type == "negative":
        return "Virtual | Upright | Reduced"
    if S_prime > S:
        return "Real | Inverted | Magnified"
    return "Real | Inverted | Reduced"
```

Before any calculation is performed, show the general default for the selected lens:
- Positive lens: `"Real | Inverted (object beyond f)"`
- Negative lens: `"Virtual | Upright | Reduced"`

**Rationale**: The dynamic label (per Clarification Q2) is derived from `S' > S` as the proxy for magnification, consistent with the thin lens model where magnification `m = -S'/S`. `|m| > 1` (i.e., `S' > S`) → magnified; `|m| < 1` → reduced.

**Edge case**: `S == S'` (magnification = −1, image same size as object) → classify as "Reduced" (conservative label for boundary condition).

---

## 6. Data Structure Design

**Decision**: Nested Python dict of lists, keyed by lens label string.

```python
LENS_DATA = {
    "Strong Positive (+100mm)": {
        "L": [40, 40, 40, 60, 60, 60, 80, 80, 80],   # object distances (cm)
        "F": [...],                                     # measured focal lengths (cm)
        "color": "#1f77b4",
        "nominal_f": 10.0,                              # cm
        "image_nature_default": "Real | Inverted (object beyond f)",
        "ref_table": {40: ..., 60: ..., 80: ...}       # avg F per L from paper
    },
    "Weak Positive (+50mm)": { ... },
    "Negative (-100mm)": { ... }
}
```

**Rationale**: Dict keyed by the exact radio button label string eliminates any mapping step — `RadioButtons` returns the label string directly in its callback. Lists for `L` and `F` are directly usable as `numpy.array()` inputs for regression.

---

## 7. Fitri et al. (2024) Data — Implementation Prerequisite

**⚠ PREREQUISITE — Must be resolved before implementation task DATA-01.**

The actual numerical data (focal length measurements at L = 40, 60, 80 cm for each of the three lens types) **must be sourced directly from the Fitri et al. (2024) paper** by the implementing developer.

The spec (FR-003, SC-006) requires all experimental data points from the paper to be represented. The `LENS_DATA` dict above (Section 6) provides the correct structure; the implementing developer must populate the `F` lists and `ref_table` dicts with the paper's tabular values before the simulation can be considered functionally complete.

**Typical value ranges** (for structural reference only — do not use as substitutes for paper data):
- Strong Positive (+100mm, f ≈ 10 cm): F values expected in the 9–12 cm range across L = 40–80 cm
- Weak Positive (+50mm, f ≈ 5 cm): F values expected in the 4.5–6 cm range
- Negative (−100mm, f ≈ −10 cm): Experimental method may differ (virtual image measurement); consult paper for the exact S and S' convention used

---

## 8. Requirements File

**Decision**: `requirements.txt` with minimum versions.

```
matplotlib>=3.5.0
numpy>=1.21.0
scipy>=1.7.0
```

**Rationale**: Python 3.8 ships with no bundled scientific stack. Minimum versions are chosen to ensure `matplotlib.widgets.TextBox` stability (3.5+) and `scipy.stats.linregress` returning `std_err` correctly (1.7+).
