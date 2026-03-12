# Quickstart: Physics Lens Simulation

## Prerequisites

- Python 3.8 or higher
- pip

## Installation

```bash
pip install -r requirements.txt
```

Or install manually:

```bash
pip install "matplotlib>=3.5.0" "numpy>=1.21.0" "scipy>=1.7.0"
```

## Run

```bash
python simulation.py
```

This opens an interactive matplotlib window. No browser, no server, no additional configuration.

## Usage

1. **Select a lens type** using the radio buttons on the left panel. All three datasets are visible at startup; the selected lens is highlighted at full opacity and the others are faded.
2. **Enter S and S'** (object-to-lens and lens-to-screen distances, both in cm) in the text input boxes.
3. **Click "Calculate"** to compute the focal length. Your result appears as a red star on the graph and details appear in the right panel.
4. **Switch lens types** at any time — the graph, regression line, and results panel update immediately. Your calculated marker is cleared when switching lenses.

## Running Tests

```bash
pytest tests/test_calculations.py
```

Tests cover: focal length computation, image nature label logic, and regression output values against known datasets.
