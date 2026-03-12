"""
Unit tests for pure calculation functions in simulation.py.

Tests cover:
    - focal_length()        : thin lens formula
    - image_nature_label()  : dynamic label logic (3 branches)
    - compute_regression()  : R², slope, intercept correctness
"""

import numpy as np
import pytest

# Import only the pure functions — this does NOT trigger plt.show()
from simulation import focal_length, image_nature_label, compute_regression, LENS_DATA


# ──────────────────────────────────────────────────────────────────────────────
# focal_length()
# ──────────────────────────────────────────────────────────────────────────────

class TestFocalLength:
    def test_equal_conjugate(self):
        """S = S' → f = S/2 (equal-conjugate special case)."""
        result = focal_length(20.0, 20.0)
        assert pytest.approx(result, abs=1e-9) == 10.0

    def test_strong_positive_typical(self):
        """S=40, S'=13.33 → f ≈ 10 cm (Strong Positive lens scenario)."""
        S, S_prime = 40.0, 40.0 / 3.0  # S' = 40/3 ≈ 13.333
        result = focal_length(S, S_prime)
        assert pytest.approx(result, abs=0.01) == 10.0

    def test_weak_positive_typical(self):
        """S=40, S'=40/7 → f ≈ 5 cm (Weak Positive lens scenario)."""
        S, S_prime = 40.0, 40.0 / 7.0
        result = focal_length(S, S_prime)
        assert pytest.approx(result, abs=0.01) == 5.0

    def test_commutativity(self):
        """Swapping S and S' gives the same focal length (formula is symmetric)."""
        assert pytest.approx(focal_length(30.0, 50.0)) == pytest.approx(focal_length(50.0, 30.0))

    def test_large_s_approaches_s_prime(self):
        """Very large S → f approaches S' (object at infinity case)."""
        result = focal_length(1e9, 10.0)
        assert pytest.approx(result, rel=1e-6) == 10.0

    def test_precision(self):
        """Result is accurate to at least 0.01 cm for typical lab values."""
        # S=60, S'=12  → f = 60*12/72 = 10 cm exactly
        result = focal_length(60.0, 12.0)
        assert pytest.approx(result, abs=0.001) == 10.0


# ──────────────────────────────────────────────────────────────────────────────
# image_nature_label()
# ──────────────────────────────────────────────────────────────────────────────

class TestImageNatureLabel:
    STRONG_POS = "Strong Positive (+100mm)"
    WEAK_POS   = "Weak Positive (+50mm)"
    NEGATIVE   = "Negative (-100mm)"

    # Negative lens — always Virtual | Upright | Reduced
    def test_negative_lens_always_virtual(self):
        assert image_nature_label(self.NEGATIVE, 40.0, 13.0) == "Virtual | Upright | Reduced"

    def test_negative_lens_regardless_of_s_prime_greater(self):
        assert image_nature_label(self.NEGATIVE, 10.0, 50.0) == "Virtual | Upright | Reduced"

    # Positive lens — S' > S → Magnified
    def test_positive_magnified_when_s_prime_greater(self):
        label = image_nature_label(self.STRONG_POS, 20.0, 30.0)
        assert label == "Real | Inverted | Magnified"

    def test_weak_positive_magnified(self):
        label = image_nature_label(self.WEAK_POS, 6.0, 30.0)
        assert label == "Real | Inverted | Magnified"

    # Positive lens — S' < S → Reduced
    def test_positive_reduced_when_s_prime_less(self):
        label = image_nature_label(self.STRONG_POS, 30.0, 20.0)
        assert label == "Real | Inverted | Reduced"

    def test_weak_positive_reduced(self):
        label = image_nature_label(self.WEAK_POS, 30.0, 6.0)
        assert label == "Real | Inverted | Reduced"

    # Boundary: S' == S → classified as Reduced (conservative boundary)
    def test_equal_s_classified_as_reduced(self):
        label = image_nature_label(self.STRONG_POS, 20.0, 20.0)
        assert label == "Real | Inverted | Reduced"


# ──────────────────────────────────────────────────────────────────────────────
# compute_regression()
# ──────────────────────────────────────────────────────────────────────────────

class TestComputeRegression:
    def _perfect_linear(self):
        """Return L and F arrays that lie exactly on y = 2*(1/L) + 3."""
        L = np.array([20.0, 40.0, 60.0, 80.0])
        F = 2.0 * (1.0 / L) + 3.0
        return L, F

    def test_returns_required_keys(self):
        L, F = self._perfect_linear()
        result = compute_regression(L, F)
        for key in ("slope", "intercept", "r_squared", "std_err", "x_line", "y_line"):
            assert key in result, f"Missing key: {key}"

    def test_perfect_fit_r_squared_is_one(self):
        L, F = self._perfect_linear()
        result = compute_regression(L, F)
        assert pytest.approx(result["r_squared"], abs=1e-9) == 1.0

    def test_perfect_fit_slope_and_intercept(self):
        L, F = self._perfect_linear()
        result = compute_regression(L, F)
        assert pytest.approx(result["slope"],     abs=1e-6) == 2.0
        assert pytest.approx(result["intercept"], abs=1e-6) == 3.0

    def test_x_line_length(self):
        L, F = self._perfect_linear()
        result = compute_regression(L, F)
        assert len(result["x_line"]) == 50
        assert len(result["y_line"]) == 50

    def test_x_line_y_line_consistent(self):
        """y_line values must match slope*x_line + intercept."""
        L, F = self._perfect_linear()
        result = compute_regression(L, F)
        expected_y = result["slope"] * result["x_line"] + result["intercept"]
        np.testing.assert_allclose(result["y_line"], expected_y, rtol=1e-9)

    def test_r_squared_realistic_noisy_data(self):
        """Noisy but correlated data should produce 0 < R² < 1."""
        rng  = np.random.default_rng(42)
        L    = np.array([40.0, 40.0, 60.0, 60.0, 80.0, 80.0])
        F    = 10.0 + rng.normal(0, 0.15, size=len(L))
        result = compute_regression(L, F)
        assert 0.0 <= result["r_squared"] <= 1.0

    def test_std_err_perfect_fit_is_zero(self):
        L, F = self._perfect_linear()
        result = compute_regression(L, F)
        assert pytest.approx(result["std_err"], abs=1e-9) == 0.0


# ──────────────────────────────────────────────────────────────────────────────
# LENS_DATA structure validation
# ──────────────────────────────────────────────────────────────────────────────

class TestLensDataStructure:
    """Verify the hardcoded data has the required keys and shape."""

    REQUIRED_KEYS = {"L", "F", "color", "nominal_f", "image_nature_default", "ref_table"}
    REF_L_VALUES  = {40, 60, 80}

    @pytest.mark.parametrize("lens_key", list(LENS_DATA.keys()))
    def test_required_keys_present(self, lens_key):
        assert self.REQUIRED_KEYS.issubset(LENS_DATA[lens_key].keys())

    @pytest.mark.parametrize("lens_key", list(LENS_DATA.keys()))
    def test_l_and_f_same_length(self, lens_key):
        data = LENS_DATA[lens_key]
        assert len(data["L"]) == len(data["F"]), (
            f"{lens_key}: L and F lists must have the same length"
        )

    @pytest.mark.parametrize("lens_key", list(LENS_DATA.keys()))
    def test_l_values_positive(self, lens_key):
        for val in LENS_DATA[lens_key]["L"]:
            assert val > 0

    @pytest.mark.parametrize("lens_key", list(LENS_DATA.keys()))
    def test_ref_table_keys(self, lens_key):
        assert set(LENS_DATA[lens_key]["ref_table"].keys()) == self.REF_L_VALUES

    def test_three_lens_types_defined(self):
        assert len(LENS_DATA) == 3

    def test_color_strings_are_hex(self):
        for lens_key, data in LENS_DATA.items():
            color = data["color"]
            assert color.startswith("#"), f"{lens_key}: color must be a hex string"
            assert len(color) in (7, 9), f"{lens_key}: hex color must be 7 or 9 chars"
