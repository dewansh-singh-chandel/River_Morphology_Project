# Automated Morphometric Characterization and GIUH Assessment

[![Python](https://img.shields.io/badge/Python-3.8+-blue.svg)](https://www.python.org/)
[![FastAPI](https://img.shields.io/badge/FastAPI-Framework-green.svg)](https://fastapi.tiangolo.com/)
[![React](https://img.shields.io/badge/React-Frontend-61DAFB.svg)](https://reactjs.org/)

A comprehensive pipeline for extracting drainage networks from Digital Elevation Models (DEMs) and predicting basin hydrologic response using the Geomorphological Instantaneous Unit Hydrograph (GIUH).

## 🚀 Overview

This tool automates the process of watershed characterization. By analyzing the physical structure of a landscape (Horton's Laws), it can predict how water will move through a basin without needing historical streamflow data. This is particularly useful for **ungauged basins** and flood risk assessment.

## ✨ Key Features

- **Web Application Dashboard:** An interactive React-based frontend dashboard for selecting coordinates and viewing analysis results.
- **Automated API Backend:** A FastAPI backend handling complex geospatial processing and generating standardized JSON responses.
- **DEM Pre-processing:** Automated sink filling and flat resolution using `pysheds`.
- **Hydraulic Analysis:** D8 flow direction and accumulation calculation.
- **Stream Network Extraction:** Automatic generation of drainage paths and Strahler stream ordering.
- **Morphometric Analysis:** Calculation of $R_b$ (Bifurcation), $R_l$ (Length), and $R_a$ (Area) ratios.
- **GIUH Simulation:** Synthetic hydrograph generation based on Rodriguez-Iturbe formulation.
- **3D Visualization:** In-browser 3D terrain viewer to provide immersive context for the drainage network.

## 📂 Project Structure

- `api.py`: The FastAPI application acting as the main backend server.
- `main.py`: The core CLI script and integration point for the geomorphological pipeline.
- `dem_processor.py`: Core logic for DEM handling and stream extraction.
- `morphometrics.py`: Mathematical implementation of Horton's Laws and basin metrics.
- `giuh_model.py`: Hydrologic simulation using geomorphological parameters.
- `visualization.py`: Generates high-resolution PNG reports and JSON data for the frontend.
- `download_real_dem.py`: Utility to fetch real elevation data for specific coordinates.
- `frontend/`: The Vite/React based web dashboard for interactive analysis and 3D visualization.

## 🛠️ Installation

1. **Clone the repository:**
   ```bash
   git clone <repo-url>
   cd project
   ```

2. **Set up the Backend (Python):**
   ```bash
   python -m venv venv
   source venv/bin/activate  # On Windows: venv\Scripts\activate
   pip install -r requirements.txt
   ```

3. **Set up the Frontend (Node.js):**
   ```bash
   cd frontend
   npm install
   ```

## 📈 Usage

### Running the Web Application
1. **Start the API Server:**
   ```bash
   uvicorn api:app --reload
   ```
2. **Start the Frontend Development Server:**
   In a new terminal window:
   ```bash
   cd frontend
   npm run dev
   ```
3. Open your browser to the local URL provided by Vite (usually `http://localhost:5173`) to use the interactive dashboard.

### Running via CLI
1. Place your DEM file (e.g., `shasta_dem.tif`) in the root directory.
2. Configure `main.py` with your filename and desired accumulation threshold.
3. Run the analysis:
   ```bash
   python main.py
   ```
4. Find your results in the `plots/` and `reports/` folders.


## 📄 License
This project is licensed under the MIT License.
