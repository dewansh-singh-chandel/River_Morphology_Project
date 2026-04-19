# Project Report: Automated Morphometric Characterization & GIUH Assessment

## 1. Executive Summary
This project provides an end-to-end computational pipeline for the hydrological analysis of river basins using Digital Elevation Models (DEMs). By integrating geomorphological principles with the Rodriguez-Iturbe GIUH (Geomorphological Instantaneous Unit Hydrograph) formulation, the system predicts a basin's hydrologic response (runoff) purely from its physical structure, without requiring historical gauge data.

### 1.1 Why is this Project Needed?
Understanding river basin dynamics is critical for sustainable water resource management and disaster mitigation. However, traditional hydrologic modeling relies heavily on historical streamflow data, which is often unavailable. 
- **Ungauged Basins:** A vast majority of the world's watersheds are ungauged, meaning they lack physical sensors to measure streamflow. This project bridges that gap by deriving predictive models solely from globally available satellite topography (DEMs).
- **Flood Risk Assessment & Climate Change:** With climate change causing increasingly erratic rainfall and extreme weather events, the ability to rapidly assess flood risks in any terrain is paramount to protecting infrastructure and lives. 
- **Resource Management:** Accurate hydrological predictions aid in agricultural planning, reservoir management, and urban development by understanding drainage efficiency.

## 2. Technical Architecture

### 2.1 Data Acquisition & Pre-processing
The system utilizes `pysheds` and `rasterio` to handle high-resolution DEM data. 
- **Sink Filling & Flat Resolution:** Raw DEMs often contain artifacts or depressions that trap "flow." The pipeline automatically fills these sinks and resolves flat areas to ensure a continuous hydraulic gradient.
- **Flow Routing:** Using the D8 algorithm, the system calculates the flow direction for every cell and subsequently derives the cumulative flow accumulation.

### 2.2 Network Extraction & Stream Ordering
- **Thresholding:** A user-defined accumulation threshold (e.g., 100 cells) identifies stream initiation points.
- **Strahler Stream Ordering:** The extracted network is classified using the Strahler system, where the junction of two streams of the same order creates a stream of the next higher order. This hierarchy is critical for Horton's Laws analysis.

### 2.3 Morphometric Characterization (Horton's Laws)
The project calculates fundamental geomorphological ratios derived from Horton's Laws to quantify the physical characteristics of the drainage basin:
- **Bifurcation Ratio ($R_b$):** The ratio of the number of stream segments of a given order to the number of segments of the next higher order. 
  * *Theory:* It indicates the degree of branching. A high $R_b$ typically represents an elongated basin with slower, spread-out runoff. A lower $R_b$ denotes a more circular basin, which tends to concentrate runoff quickly, leading to sharper, higher peak flows and an increased risk of flash floods.
- **Length Ratio ($R_l$):** The ratio of the mean length of streams of a given order to the mean length of streams of the next lower order.
  * *Theory:* It helps understand the scale of the drainage network. Higher length ratios indicate longer travel times for water to reach the basin outlet, thereby delaying the time to peak ($t_p$) in the hydrograph.
- **Area Ratio ($R_a$):** The ratio of the mean drainage area of streams of a given order to the mean area of streams of the next lower order.
  * *Theory:* It reflects the spatial growth of the catchment area. A higher area ratio implies that a larger volume of runoff is contributing to higher-order streams, directly influencing the total discharge volume.
- **Drainage Density ($D_d$):** Total stream length per unit area. 
  * *Theory:* It is a measure of landscape dissectivity. High drainage density typically occurs in areas with impermeable soils and sparse vegetation, resulting in rapid runoff concentration and higher peak discharges. Lower density indicates permeable soils and slower groundwater flow.

### 2.4 GIUH Modeling
The core innovation is the translation of these static geomorphological ratios into dynamic hydrologic responses using the **Rodriguez-Iturbe and Valdes (1979)** formulation:
- **Peak Discharge ($q_p$):** Derived from $R_l$ and stream velocity. Dictates the maximum runoff intensity.
- **Time to Peak ($t_p$):** Derived from $R_b, R_a, R_l,$ and stream velocity. Indicates how quickly the flood wave will reach the outlet.
- **Result:** A synthetic unit hydrograph that represents how the basin would respond to a unit pulse of rainfall.

## 3. Web Application Application Architecture
The project has evolved from a CLI script into a fully-fledged, interactive web application:
- **FastAPI Backend:** Provides robust API endpoints to trigger automated DEM downloading, processing, and morphometric analysis in real-time. It includes custom recursive sanitization to successfully serialize complex non-standard objects (`pysheds` elements and NumPy arrays) into standard JSON responses, ensuring smooth client-server communication.
- **React/Vite Frontend Dashboard:** Features an interactive split-pane interface allowing users to drop a pin on a web map to select a region of interest, execute the pipeline, and view dynamically generated morphometric plots, drainage statistics, and GIUH results.
- **3D Terrain Viewer:** An immersive WebGL/Three.js integrated interface (in progress) to provide spatial context by visualizing the DEM terrain in 3D alongside the extracted stream network.

## 4. Results & Visualization
The pipeline generates high-fidelity visual reports:
1.  **Drainage Network Map:** Stream paths overlaid on a grayscale topographic background.
2.  **Flow Accumulation:** Log-scaled heatmap showing the intensity of water convergence.
3.  **Stream Order Map:** Color-coded visualization of the stream hierarchy.
4.  **GIUH Plot:** The predicted hydrograph curve, providing actionable data for flood forecasting and water resource management.


## 4. Conclusion
This project successfully bridges the gap between raw topographic data and hydrologic prediction. It provides a robust framework for understanding basin behavior in ungauged regions, making it a valuable tool for environmental engineering and watershed management.
