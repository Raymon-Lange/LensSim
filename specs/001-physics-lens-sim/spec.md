# Feature Specification: Physics Lens Simulation — Interactive Data Visualization

**Feature Branch**: `001-physics-lens-sim`
**Created**: 2026-03-10
**Status**: Draft
**Input**: User description: "Build a Python-based interactive data visualization simulation for university-level physics students based on the Fitri et al. (2024) lens characteristics experiment."

---

## User Scenarios & Testing *(mandatory)*

### User Story 1 - Explore Experimental Lens Data (Priority: P1)

A physics student opens the simulation and immediately sees all experimental data points from the Fitri et al. (2024) paper plotted on the center graph, color-coded by lens type. The student selects a lens type using the radio buttons on the left panel. The graph updates to highlight that lens's data, draw a best-fit regression line, and show its equation and R² value. The right panel displays the statistical summary (R², standard error) and a reference table of average focal lengths at standardized object distances.

**Why this priority**: This is the core educational value of the tool — allowing students to visually compare real experimental results across lens types without needing to perform the physical experiment themselves.

**Independent Test**: Can be fully tested by launching the simulation, selecting each of the three lens types in turn, and verifying that the graph and results panel update correctly for each selection.

**Acceptance Scenarios**:

1. **Given** the simulation is open and no lens is selected, **When** the student selects "Strong Positive (+100mm)" lens, **Then** all three datasets remain visible on the graph — the selected lens's data is shown at full opacity with a regression line, equation, and R² annotation; the other two datasets are faded/dimmed. The right panel shows the matching statistics and reference table.
2. **Given** a lens type is selected, **When** the student switches to a different lens type, **Then** the graph and results panel update immediately without requiring any other action.
3. **Given** any lens type is selected and a calculation has been performed, **Then** the right panel displays a dynamic image nature label derived from the student's actual S and S' values: "Real | Inverted | Magnified" when S' > S, "Real | Inverted | Reduced" when S' < S (both for positive lenses), or "Virtual | Upright | Reduced" for the negative lens. Before any calculation, the label shows the general property for the selected lens type.

---

### User Story 2 - Calculate and Compare Student's Own Measurement (Priority: P2)

A student enters their own measured object-to-lens distance (S) and lens-to-screen distance (S') into the input fields on the left panel and clicks the "Calculate" button. The simulation computes the focal length using the thin lens formula and displays the computed value in the right panel. A distinct marker (e.g., a red star) appears on the center graph, showing where the student's result falls relative to the experimental data and the regression line for the selected lens type.

**Why this priority**: This is the primary interactive learning moment — students see how their own measurements compare against peer-reviewed experimental benchmarks, reinforcing the connection between hands-on lab work and published data.

**Independent Test**: Can be fully tested by entering valid S and S' values, clicking Calculate, and verifying that the computed focal length appears in the results panel and that a distinct marker is plotted on the graph.

**Acceptance Scenarios**:

1. **Given** a lens type is selected and valid S and S' values are entered, **When** the student clicks "Calculate", **Then** the right panel displays the computed focal length and a distinct marker appears on the graph at the correct (1/L, F) coordinate.
2. **Given** the student submits a new calculation, **When** the graph updates, **Then** any previously plotted student marker is replaced by the new one (only one student marker is shown at a time).
3. **Given** S or S' is missing or non-numeric, **When** the student clicks "Calculate", **Then** the results panel shows a clear, friendly error message and no marker is plotted.

---

### User Story 3 - Understand Image Formation Properties (Priority: P3)

A student selects a lens type and refers to the right results panel for a quick conceptual summary of what kind of image that lens produces. The label — "Real | Inverted | Magnified" for positive lenses or "Virtual | Upright | Reduced" for the negative lens — reinforces the theoretical properties associated with each lens type, linking the visual data to optics theory.

**Why this priority**: Provides conceptual anchoring alongside quantitative results, supporting understanding rather than just number-crunching. It is lower priority than data exploration and calculation because it adds context rather than functionality.

**Independent Test**: Can be tested by selecting each lens type and confirming the image nature label changes correctly in the right panel.

**Acceptance Scenarios**:

1. **Given** a positive lens type is selected and a calculation has been performed with S' > S, **Then** the image nature label reads "Real | Inverted | Magnified".
2. **Given** a positive lens type is selected and a calculation has been performed with S' < S, **Then** the image nature label reads "Real | Inverted | Reduced".
3. **Given** the negative lens type is selected, **Then** the image nature label reads "Virtual | Upright | Reduced" (regardless of S and S' values).

---

### Edge Cases

- What happens when S or S' is entered as zero or a negative number? The simulation must reject the input and display an informative error.
- What happens when the computed focal length falls far outside the range of the experimental data (extreme outlier)? The graph axes must still render legibly and the student marker must remain visible.
- What happens if the student clicks "Calculate" without selecting a lens type? The simulation must prompt the student to first select a lens.
- What happens when the student changes the lens type after having already plotted a student marker? The student marker should be cleared, since it may no longer be contextually relevant to the newly selected lens.

---

## Requirements *(mandatory)*

### Functional Requirements

**Layout & Startup**

- **FR-001**: The simulation MUST open as a single, self-contained interactive window divided into three panels: left (controls), center (graph), and right (results).
- **FR-002**: The simulation MUST be launchable with a single command (`python simulation.py`) with no additional setup steps beyond having the required libraries installed.
- **FR-003**: The simulation MUST display all experimental data from Fitri et al. (2024) pre-loaded on the center graph at startup, color-coded by lens type, so students see real data immediately upon opening.

**Left Control Panel**

- **FR-004**: The control panel MUST provide radio buttons allowing the student to select exactly one of three lens types: Strong Positive (+100mm), Weak Positive (+50mm), and Negative (-100mm).
- **FR-005**: The control panel MUST provide two labeled text input fields for entering object-to-lens distance (S, in cm) and lens-to-screen distance (S', in cm).
- **FR-006**: The control panel MUST provide a "Calculate" button that triggers focal length computation and graph/results update when clicked.

**Center Graph**

- **FR-007**: The center graph MUST display a scatter plot with 1/L (inverse of object distance, in cm⁻¹) on the x-axis and computed focal length F (in cm) on the y-axis.
- **FR-008**: Each data point MUST be color-coded by lens type, and the graph MUST include a legend identifying the colors.
- **FR-009**: When a lens type is selected, the graph MUST draw a linear regression line through that lens's data points and annotate it with the regression equation and R² value. The selected lens's data MUST be rendered at full opacity; the other two datasets MUST be visually de-emphasized (faded/dimmed) but remain visible on the graph.
- **FR-010**: When the student submits a calculation, the graph MUST plot a visually distinct marker (clearly differentiated from experimental data points) showing the student's result at the correct (1/L, F) coordinate.
- **FR-011**: The graph MUST update dynamically (without re-launching the application) in response to lens selection changes and new calculations.

**Right Results Panel**

- **FR-012**: The results panel MUST display the most recently computed focal length (from the student's S and S' inputs).
- **FR-013**: The results panel MUST display the R² value and standard error for the currently selected lens's regression.
- **FR-014**: The results panel MUST display a dynamic image nature label. Before calculation, it shows the general property for the selected lens type. After calculation, it derives the precise label from the student's S and S' values: "Real | Inverted | Magnified" when S' > S (positive lens), "Real | Inverted | Reduced" when S' < S (positive lens), or "Virtual | Upright | Reduced" for the negative lens (always).
- **FR-015**: The results panel MUST display a reference table showing the paper's average F values at object distances L = 40 cm, 60 cm, and 80 cm for the selected lens type.
- **FR-016**: The results panel MUST be rendered within the main figure (not as a separate window or dialog).

**Calculation & Validation**

- **FR-017**: The simulation MUST compute focal length using the thin lens formula: 1/f = 1/S + 1/S'.
- **FR-018**: The simulation MUST reject non-numeric, zero, or negative values for S and S', and display a clear error message in the results panel without crashing.
- **FR-019**: If the student clicks "Calculate" without selecting a lens type, the simulation MUST prompt the student to select one.

### Key Entities

- **Lens Type**: One of three selectable optical elements (Strong Positive +100mm, Weak Positive +50mm, Negative -100mm). Determines which experimental dataset is highlighted, which regression is drawn, which image nature label is shown, and which reference table is displayed.
- **Experimental Data Point**: A single measured observation from Fitri et al. (2024), consisting of object distance L (cm), computed focal length F (cm), and associated lens type. Hardcoded into the simulation. Plotted as (1/L, F) on the center graph.
- **Student Measurement**: A user-provided pair of distances (S, S') from which the simulation computes a focal length and plots it as a highlighted marker on the graph.
- **Regression Model**: A linear fit computed over the experimental data for the selected lens type, producing a slope, intercept, R² value, and standard error used for annotation and results display.
- **Reference Table**: A fixed lookup of average published focal lengths from the paper at L = 40, 60, and 80 cm, displayed per selected lens type.

---

## Success Criteria *(mandatory)*

### Measurable Outcomes

- **SC-001**: A student can select a lens type and see a fully updated graph and results panel within 1 second of interaction, with no perceptible lag.
- **SC-002**: A student can enter S and S', click Calculate, and see their result plotted and labeled within 1 second.
- **SC-003**: All three lens types produce distinct, visually distinguishable data point colors and markers on the graph, verified by visual inspection.
- **SC-004**: Invalid inputs (zero, negative, non-numeric) are rejected 100% of the time with a user-visible error message, and the application does not crash or produce a silent failure.
- **SC-005**: The simulation correctly computes focal length to within 0.01 cm accuracy for any valid S and S' inputs, as verified against independent hand calculation.
- **SC-006**: All experimental data points from Fitri et al. (2024) are represented on the graph, covering all three lens types and all object distance conditions (L = 40, 60, 80 cm).
- **SC-007**: The regression equation and R² annotation on the graph match the values independently computed from the same dataset (within rounding tolerance).
- **SC-008**: A first-time user with no prior instruction can complete a measurement (select lens, enter S and S', click Calculate, read result) in under 2 minutes.

---

## Clarifications

### Session 2026-03-10

- Q: When a lens type is selected, do the other datasets get hidden or remain visible but dimmed? → A: All three datasets always visible; selected lens is full-opacity, others are faded/dimmed.
- Q: Should the image nature label (Magnified/Reduced) be static per lens type or dynamic based on student's S and S'? → A: Dynamic — label updates after Calculate based on ratio of S' to S; negative lens always shows "Virtual | Upright | Reduced".

---

## Assumptions

- The Fitri et al. (2024) paper provides sufficient tabular data (measurements at L = 40, 60, 80 cm for each of the three lens types) to hardcode all experimental data points directly in the script.
- The x-axis variable "1/L" uses L as the object-to-lens distance (S), consistent with standard notation in the referenced paper.
- "Image nature" classification assumes the standard single-thin-lens model: positive lenses with the object beyond the focal point produce real, inverted, magnified or reduced images; negative lenses always produce virtual, upright, reduced images. The simplified label used covers the typical lab condition.
- Students are assumed to be running the simulation on a standard university computer with Python and the required libraries (matplotlib, numpy, scipy) already installed.
- No data persistence is required — the simulation is stateless between sessions (student measurements are not saved).
- The simulation does not need to support accessibility features (screen readers, high-contrast modes) beyond default matplotlib rendering.
