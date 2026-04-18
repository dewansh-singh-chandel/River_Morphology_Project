# Automated Morphometric Characterization and GIUH Assessment

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Framework-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-Frontend-61DAFB.svg)](https://reactjs.org/)

A comprehensive pipeline for extracting drainage networks from Digital Elevation Models (DEMs) and predicting basin hydrologic response using the Geomorphological Instantaneous Unit Hydrograph (GIUH).

## 🚀 Overview

This tool automates the process of watershed characterization. By analyzing the physical structure of a landscape (Horton's Laws), it can predict how water will move through a basin without needing historical streamflow data. This is particularly useful for **ungauged basins** and flood risk assessment.

## ✨ Key Features

- **DEM Pre-processing:** Automated sink filling and flat resolution using `pysheds`.
- **Hydraulic Analysis:** D8 flow direction and accumulation calculation.
- **Stream Network Extraction:** Automatic generation of drainage paths and Strahler stream ordering.
- **Morphometric Analysis:** Calculation of $R_b$ (Bifurcation), $R_l$ (Length), and $R_a$ (Area) ratios.
- **GIUH Simulation:** Synthetic hydrograph generation based on Rodriguez-Iturbe formulation.
- **Professional Visualization:** Modern plots for networks, accumulation, and hydrographs using `Seaborn`.

## 📂 Project Structure

- `main.py`: The entry point that orchestrates the entire analysis.
- `dem_processor.py`: Core logic for DEM handling and stream extraction.
- `morphometrics.py`: Mathematical implementation of Horton's Laws and basin metrics.
- `giuh_model.py`: Hydrologic simulation using geomorphological parameters.
- `visualization.py`: Generates high-resolution PNG reports.
- `download_real_dem.py`: Utility to fetch real elevation data for specific coordinates.
- `frontend/`: (In Progress) A React-based web dashboard for interactive analysis.

## 🛠️ Installation

1. **Clone the repository:**
   ```bash
   git clone <repo-url>
   cd project
   ```

2. **Set up a Virtual Environment:**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   ```

3. **Install Dependencies:**
   ```bash
   pip install -r requirements.txt
   ```

## 📈 Usage

1. Place your DEM file (e.g., `shasta_dem.tif`) in the root directory.
2. Configure `main.py` with your filename and desired accumulation threshold.
3. Run the analysis:
   ```bash
   python main.py
   ```
4. Find your results in the `plots/` and `reports/` folders.


## 📄 License
This project is licensed under the MIT License.
