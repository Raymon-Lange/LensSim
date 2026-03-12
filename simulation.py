"""
Fitri et al. (2024) — Lens Characteristics Simulation
======================================================
Interactive data visualization for university-level physics students.

Simulates the lens characteristics experiment from:
    Fitri et al. (2024) — Lens Characteristics Experiment

Layout:
    Left   : Control panel (lens selector, S / S' inputs, Calculate button)
    Centre : Scatter plot of 1/L vs Focal Length F, with live regression line
    Right  : Results panel (computed F, R², SE, image nature, reference table)

Usage:
    python simulation.py

Data Note:
    # TODO: F lists and ref_table values below are physically realistic
    # placeholders.  Replace every value marked with a TODO comment with the
    # actual measured values from Fitri et al. (2024) before use in class.
"""

import numpy as np
import matplotlib.pyplot as plt
import matplotlib.gridspec as gridspec
from matplotlib.widgets import RadioButtons, TextBox, Button
from scipy import stats


# ──────────────────────────────────────────────────────────────────────────────
# EXPERIMENTAL DATA
# ──────────────────────────────────────────────────────────────────────────────
# TODO: Replace ALL F lists and ref_table values with actual data from the paper.
# L : object-to-lens distances (cm); one entry per measurement trial.
# F : measured focal lengths (cm) computed from each (S, S') pair in the paper.
# ref_table : paper's published average F at the three standard object distances.

LENS_DATA = {
    "Strong Positive (+100mm)": {
        "L":   [40,   40,   40,   60,   60,   60,   80,   80,   80],   # TODO
        "F":   [10.1,  9.9, 10.2, 10.0, 10.3,  9.8,  9.9, 10.1, 10.0], # TODO
        "color": "#1f77b4",
        "nominal_f": 10.0,
        "image_nature_default": "Real | Inverted\n(object beyond focal point)",
        "ref_table": {40: 10.07, 60: 10.03, 80: 10.00},  # TODO
    },
    "Weak Positive (+50mm)": {
        "L":   [40,  40,  40,  60,  60,  60,  80,  80,  80],           # TODO
        "F":   [5.1, 4.9, 5.2, 5.0, 5.2, 4.9, 4.9, 5.1, 5.0],         # TODO
        "color": "#2ca02c",
        "nominal_f": 5.0,
        "image_nature_default": "Real | Inverted\n(object beyond focal point)",
        "ref_table": {40: 5.07, 60: 5.03, 80: 5.00},  # TODO
    },
    "Negative (-100mm)": {
        "L":   [40,    40,    40,    60,    60,    60,    80,    80,    80],    # TODO
        "F":   [-10.1, -9.8, -10.3, -10.0, -10.2, -9.9, -10.2, -9.9, -10.1], # TODO
        "color": "#d62728",
        "nominal_f": -10.0,
        "image_nature_default": "Virtual | Upright | Reduced",
        "ref_table": {40: -10.07, 60: -10.03, 80: -10.07},  # TODO
    },
}


# ──────────────────────────────────────────────────────────────────────────────
# PURE CALCULATION FUNCTIONS  (importable from tests without triggering the UI)
# ──────────────────────────────────────────────────────────────────────────────

def focal_length(S: float, S_prime: float) -> float:
    """Return focal length via thin lens formula: 1/f = 1/S + 1/S'."""
    return 1.0 / (1.0 / S + 1.0 / S_prime)


def image_nature_label(lens_key: str, S: float, S_prime: float) -> str:
    """
    Return a dynamic image-nature label based on lens type and S / S' ratio.

    Negative lens  → always Virtual | Upright | Reduced.
    Positive lens  → Magnified when S' > S (|m| > 1), Reduced otherwise.
    """
    if "Negative" in lens_key:
        return "Virtual | Upright | Reduced"
    if S_prime > S:
        return "Real | Inverted | Magnified"
    return "Real | Inverted | Reduced"


def compute_regression(L_arr: np.ndarray, F_arr: np.ndarray) -> dict:
    """
    Fit a linear regression of F vs 1/L using scipy.stats.linregress.

    Returns a dict with:
        slope, intercept, r_squared, std_err,
        x_line (50-point range), y_line (fitted values).
    """
    x = 1.0 / L_arr
    slope, intercept, r_value, _p, std_err = stats.linregress(x, F_arr)
    x_line = np.linspace(x.min() * 0.95, x.max() * 1.05, 50)
    y_line = slope * x_line + intercept
    return {
        "slope":     slope,
        "intercept": intercept,
        "r_squared": r_value ** 2,
        "std_err":   std_err,
        "x_line":    x_line,
        "y_line":    y_line,
    }


# ──────────────────────────────────────────────────────────────────────────────
# MAIN SIMULATION
# ──────────────────────────────────────────────────────────────────────────────

def main() -> None:  # noqa: C901 (complexity is inherent in a single-file UI)
    """Build the interactive matplotlib figure and enter the event loop."""

    # ── Application state ──────────────────────────────────────────────────
    # All mutable UI state lives in this dict; callbacks close over it.
    state = {
        "active_lens":    None,   # Key of the currently selected lens
        "regression":     None,   # Output of compute_regression() for active lens
        "student_result": None,   # Dict with S, S_prime, F_computed, etc.
        "scatter_artists": {},    # lens_key → PathCollection (for alpha control)
        "regression_line": None,  # Line2D for the current regression line
        "reg_annotation":  None,  # Text annotation (equation + R²)
        "student_marker":  None,  # PathCollection for the red-star marker
    }

    # ── Figure & layout ────────────────────────────────────────────────────
    fig = plt.figure(figsize=(14, 7))
    fig.patch.set_facecolor("#f5f6fa")
    fig.suptitle(
        "Fitri et al. (2024) — Lens Characteristics Simulation",
        fontsize=13, fontweight="bold", y=0.98, color="#2c3e50",
    )

    # Two-column GridSpec for the centre graph and right results panel.
    # The left widget panel is laid out with fig.add_axes() in figure coords.
    gs = gridspec.GridSpec(
        1, 2, width_ratios=[0.60, 0.40], figure=fig,
    )
    gs.update(left=0.22, right=0.97, top=0.91, bottom=0.10, wspace=0.06)

    ax_graph = fig.add_subplot(gs[0, 0])
    ax_graph.set_facecolor("#ffffff")

    ax_results = fig.add_subplot(gs[0, 1])
    ax_results.set_facecolor("#f0f3f4")
    ax_results.axis("off")

    # Thin vertical divider between left widget panel and centre graph
    fig.add_artist(
        plt.Line2D([0.205, 0.205], [0.08, 0.94],
                   transform=fig.transFigure,
                   color="#bdc3c7", linewidth=1.0)
    )

    # ── Initial scatter plot (all three datasets at full opacity) ──────────
    for lens_key, data in LENS_DATA.items():
        L_arr = np.array(data["L"], dtype=float)
        F_arr = np.array(data["F"], dtype=float)
        artist = ax_graph.scatter(
            1.0 / L_arr, F_arr,
            color=data["color"],
            label=lens_key,
            s=65,
            alpha=1.0,
            zorder=2,
            edgecolors="white",
            linewidths=0.4,
        )
        state["scatter_artists"][lens_key] = artist

    ax_graph.set_xlabel("1 / L   (cm⁻¹)", fontsize=11, labelpad=6)
    ax_graph.set_ylabel("Focal Length  F   (cm)", fontsize=11, labelpad=6)
    ax_graph.set_title("Object-Distance Inverse  vs  Focal Length", fontsize=10, pad=8)
    ax_graph.legend(loc="lower right", fontsize=8.5, framealpha=0.9, edgecolor="#bdc3c7")
    ax_graph.grid(True, alpha=0.25, linestyle="--")
    ax_graph.axhline(0, color="#7f8c8d", linewidth=0.7, linestyle=":", alpha=0.6)
    ax_graph.tick_params(labelsize=9)

    # ── Results panel renderer ─────────────────────────────────────────────
    def update_results_panel(error: str | None = None) -> None:
        """Clear and redraw the right results panel."""
        ax_results.cla()
        ax_results.axis("off")
        ax_results.set_facecolor("#f0f3f4")

        def rt(x: float, y: float, text: str, **kw):
            return ax_results.text(
                x, y, text, transform=ax_results.transAxes, va="top", **kw
            )

        # ── Error state ──
        if error is not None:
            rt(0.06, 0.68, "⚠  Input Error",
               fontsize=11, fontweight="bold", color="#c0392b")
            rt(0.06, 0.56, error, fontsize=9.5, color="#922b21")
            fig.canvas.draw_idle()
            return

        # ── No lens selected ──
        if state["active_lens"] is None:
            rt(0.06, 0.58,
               "← Select a lens type\n   to view results.",
               fontsize=10, color="#7f8c8d")
            fig.canvas.draw_idle()
            return

        data = LENS_DATA[state["active_lens"]]
        reg  = state["regression"]
        sr   = state["student_result"]

        # Header
        rt(0.06, 0.97, "Results", fontsize=12, fontweight="bold", color="#2c3e50")
        rt(0.06, 0.90, state["active_lens"],
           fontsize=8.5, color="#7f8c8d", style="italic")

        # Separator
        ax_results.plot(
            [0.04, 0.96], [0.865, 0.865],
            color="#bdc3c7", linewidth=0.8, transform=ax_results.transAxes,
        )

        # Regression statistics
        rt(0.06, 0.84, "Regression Statistics",
           fontsize=10, fontweight="bold", color="#2c3e50")
        if reg:
            rt(0.06, 0.77, f"R²  =  {reg['r_squared']:.4f}", fontsize=10, family="monospace")
            rt(0.06, 0.71, f"SE  =  {reg['std_err']:.6f}", fontsize=10, family="monospace")
        else:
            rt(0.06, 0.77, "R²  =  —", fontsize=10, family="monospace", color="#95a5a6")
            rt(0.06, 0.71, "SE  =  —", fontsize=10, family="monospace", color="#95a5a6")

        ax_results.plot(
            [0.04, 0.96], [0.665, 0.665],
            color="#bdc3c7", linewidth=0.8, transform=ax_results.transAxes,
        )

        # Student measurement
        rt(0.06, 0.64, "Your Measurement",
           fontsize=10, fontweight="bold", color="#2c3e50")
        if sr:
            rt(0.06, 0.57,
               f"f  =  {sr['F_computed']:.2f}  cm",
               fontsize=11, fontweight="bold", color="#c0392b", family="monospace")
            nature = sr["image_nature"]
        else:
            rt(0.06, 0.57,
               "f  =  —   (enter S and S')",
               fontsize=9.5, color="#95a5a6", family="monospace")
            nature = data["image_nature_default"]

        # Image nature label
        rt(0.06, 0.49, "Image Nature",
           fontsize=10, fontweight="bold", color="#2c3e50")
        rt(0.06, 0.42, nature, fontsize=9, color="#2c3e50",
           bbox=dict(
               boxstyle="round,pad=0.4",
               facecolor="#d5e8d4" if "Real" in nature else "#dae8fc",
               edgecolor="#bdc3c7",
               alpha=0.9,
           ))

        ax_results.plot(
            [0.04, 0.96], [0.345, 0.345],
            color="#bdc3c7", linewidth=0.8, transform=ax_results.transAxes,
        )

        # Reference table
        rt(0.06, 0.32, "Paper Reference  (avg F per L)",
           fontsize=10, fontweight="bold", color="#2c3e50")
        rt(0.06, 0.25,
           f"{'L (cm)':^10}  {'Avg F (cm)':^12}",
           fontsize=9, family="monospace", color="#2c3e50")
        ax_results.plot(
            [0.04, 0.96], [0.215, 0.215],
            color="#bdc3c7", linewidth=0.6, transform=ax_results.transAxes,
        )
        for i, (L_val, F_val) in enumerate(sorted(data["ref_table"].items())):
            rt(0.06, 0.19 - i * 0.065,
               f"{L_val:^10}  {F_val:^12.2f}",
               fontsize=9, family="monospace")

        fig.canvas.draw_idle()

    # ── Widgets (left panel, figure coordinates) ───────────────────────────

    # Section header text
    fig.text(0.105, 0.925, "CONTROL PANEL",
             fontsize=8, color="#7f8c8d", ha="center",
             fontweight="bold", transform=fig.transFigure)

    # RadioButtons — lens type selector
    ax_radio = fig.add_axes([0.01, 0.54, 0.185, 0.35])
    ax_radio.set_facecolor("#f5f6fa")
    radio = RadioButtons(
        ax_radio,
        list(LENS_DATA.keys()),
        active=0,
        activecolor="#2c3e50",
    )
    ax_radio.set_title("Lens Type", fontsize=9, pad=5, fontweight="bold", color="#2c3e50")
    for lbl in radio.labels:
        lbl.set_fontsize(8.5)

    # S input label + TextBox
    fig.text(0.015, 0.528, "S — Object Distance (cm)",
             fontsize=8, color="#2c3e50", transform=fig.transFigure)
    ax_s = fig.add_axes([0.015, 0.43, 0.175, 0.075])
    tb_s = TextBox(ax_s, "", initial="", label_pad=0.01)
    tb_s.text_disp.set_fontsize(10)

    # S' input label + TextBox
    fig.text(0.015, 0.405, "S'— Image Distance (cm)",
             fontsize=8, color="#2c3e50", transform=fig.transFigure)
    ax_sp = fig.add_axes([0.015, 0.31, 0.175, 0.075])
    tb_sp = TextBox(ax_sp, "", initial="", label_pad=0.01)
    tb_sp.text_disp.set_fontsize(10)

    # Calculate button
    ax_btn = fig.add_axes([0.035, 0.175, 0.145, 0.095])
    btn_calc = Button(ax_btn, "Calculate", color="#2980b9", hovercolor="#1a6fa3")
    btn_calc.label.set_color("white")
    btn_calc.label.set_fontsize(11)
    btn_calc.label.set_fontweight("bold")

    # Hint text below button
    fig.text(0.105, 0.155, "Press Enter or click Calculate",
             fontsize=7, color="#95a5a6", ha="center", transform=fig.transFigure)

    # ── Callbacks ─────────────────────────────────────────────────────────

    def _remove_artist(key: str) -> None:
        """Safely remove a matplotlib artist stored in state[key]."""
        artist = state.get(key)
        if artist is not None:
            try:
                artist.remove()
            except ValueError:
                pass
            state[key] = None

    def on_lens_change(label: str) -> None:
        """Called when a new lens radio button is selected."""
        state["active_lens"] = label

        # Dim non-selected datasets; highlight selected one
        for key, artist in state["scatter_artists"].items():
            if key == label:
                artist.set_alpha(1.0)
                artist.set_zorder(3)
            else:
                artist.set_alpha(0.18)
                artist.set_zorder(1)

        # Replace regression line and annotation
        _remove_artist("regression_line")
        _remove_artist("reg_annotation")

        data  = LENS_DATA[label]
        L_arr = np.array(data["L"], dtype=float)
        F_arr = np.array(data["F"], dtype=float)
        reg   = compute_regression(L_arr, F_arr)
        state["regression"] = reg

        color = data["color"]
        (line,) = ax_graph.plot(
            reg["x_line"], reg["y_line"],
            color=color, linewidth=1.8, linestyle="--", zorder=4, alpha=0.85,
        )
        state["regression_line"] = line

        sign    = "+" if reg["intercept"] >= 0 else "−"
        eq_text = (
            f"y = {reg['slope']:.3f}x {sign} {abs(reg['intercept']):.3f}\n"
            f"R² = {reg['r_squared']:.4f}"
        )
        state["reg_annotation"] = ax_graph.annotate(
            eq_text,
            xy=(0.03, 0.97), xycoords="axes fraction",
            fontsize=8.5, va="top", color=color,
            bbox=dict(
                boxstyle="round,pad=0.35",
                facecolor="white", alpha=0.85, edgecolor=color,
            ),
        )

        # Clear student result when lens changes (no longer contextually valid)
        _remove_artist("student_marker")
        state["student_result"] = None

        update_results_panel()

    def on_calculate(event) -> None:
        """Called when the Calculate button is clicked (or Enter is pressed)."""
        # Guard: lens must be selected
        if state["active_lens"] is None:
            update_results_panel(error="Please select a\nlens type first.")
            return

        # Parse inputs
        try:
            S       = float(tb_s.text.strip())
            S_prime = float(tb_sp.text.strip())
        except ValueError:
            update_results_panel(error="S and S' must be\nvalid numbers.")
            return

        # Validate sign and magnitude
        if S <= 0 or S_prime <= 0:
            update_results_panel(
                error="S and S' must be\npositive numbers (> 0)."
            )
            return

        # Compute result
        F_computed = focal_length(S, S_prime)
        x_coord    = 1.0 / S
        nature     = image_nature_label(state["active_lens"], S, S_prime)

        state["student_result"] = {
            "S":          S,
            "S_prime":    S_prime,
            "F_computed": F_computed,
            "x_coord":    x_coord,
            "image_nature": nature,
        }

        # Replace student marker
        _remove_artist("student_marker")
        state["student_marker"] = ax_graph.scatter(
            [x_coord], [F_computed],
            marker="*", s=350, color="#e74c3c", zorder=5,
            edgecolors="#922b21", linewidths=0.8,
            label="Your result",
        )

        # Re-scale axes so outlier markers remain visible
        ax_graph.relim()
        ax_graph.autoscale_view()

        update_results_panel()

    # Wire callbacks
    radio.on_clicked(on_lens_change)
    btn_calc.on_clicked(on_calculate)

    # Allow Enter key in either TextBox to trigger calculation
    tb_s.on_submit(on_calculate)
    tb_sp.on_submit(on_calculate)

    # Initialise with the first lens pre-selected
    on_lens_change(list(LENS_DATA.keys())[0])

    plt.show()


if __name__ == "__main__":
    main()
