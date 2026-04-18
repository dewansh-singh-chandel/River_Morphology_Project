# Project Report: Automated Morphometric Characterization & GIUH Assessment

## 1. Executive Summary
This project provides an end-to-end computational pipeline for the hydrological analysis of river basins using Digital Elevation Models (DEMs). By integrating geomorphological principles with the Rodriguez-Iturbe GIUH (Geomorphological Instantaneous Unit Hydrograph) formulation, the system predicts a basin's hydrologic response (runoff) purely from its physical structure, without requiring historical gauge data.

## 2. Technical Architecture

### 2.1 Data Acquisition & Pre-processing
The system utilizes `pysheds` and `rasterio` to handle high-resolution DEM data. 
- **Sink Filling & Flat Resolution:** Raw DEMs often contain artifacts or depressions that trap "flow." The pipeline automatically fills these sinks and resolves flat areas to ensure a continuous hydraulic gradient.
- **Flow Routing:** Using the D8 algorithm, the system calculates the flow direction for every cell and subsequently derives the cumulative flow accumulation.

### 2.2 Network Extraction & Stream Ordering
- **Thresholding:** A user-defined accumulation threshold (e.g., 100 cells) identifies stream initiation points.
- **Strahler Stream Ordering:** The extracted network is classified using the Strahler system, where the junction of two streams of the same order creates a stream of the next higher order. This hierarchy is critical for Horton's Laws analysis.

### 2.3 Morphometric Characterization (Horton's Laws)
The project calculates fundamental geomorphological ratios:
- **Bifurcation Ratio ($R_b$):** Measures the degree of branching in the stream network.
- **Length Ratio ($R_l$):** Relates the mean lengths of streams of successive orders.
- **Area Ratio ($R_a$):** Relates the mean drainage areas of successive orders.
- **Drainage Density:** Total stream length per unit area, indicating landscape dissectivity and runoff efficiency.

### 2.4 GIUH Modeling
The core innovation is the translation of these static geomorphological ratios into dynamic hydrologic responses using the **Rodriguez-Iturbe and Valdes (1979)** formulation:
- **Peak Discharge ($q_p$):** Derived from $R_l$ and stream velocity.
- **Time to Peak ($t_p$):** Derived from $R_b, R_a, R_l,$ and stream velocity.
- **Result:** A synthetic unit hydrograph that represents how the basin would respond to a unit pulse of rainfall.

## 3. Results & Visualization
The pipeline generates high-fidelity visual reports:
1.  **Drainage Network Map:** Stream paths overlaid on a grayscale topographic background.
2.  **Flow Accumulation:** Log-scaled heatmap showing the intensity of water convergence.
3.  **Stream Order Map:** Color-coded visualization of the stream hierarchy.
4.  **GIUH Plot:** The predicted hydrograph curve, providing actionable data for flood forecasting and water resource management.


## 4. Conclusion
This project successfully bridges the gap between raw topographic data and hydrologic prediction. It provides a robust framework for understanding basin behavior in ungauged regions, making it a valuable tool for environmental engineering and watershed management.
