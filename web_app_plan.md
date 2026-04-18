# Project Plan: River Modeling Interactive Dashboard

## Objective
Create a modern, full-stack web application to automate DEM acquisition, morphometric analysis, and GIUH modeling, featuring a real-time 3D terrain and drainage network viewer.

## 1. Backend: FastAPI (Python)
*   **API Framework:** FastAPI for high-performance, asynchronous endpoints.
*   **Enhanced DEM Downloader (`dem_utils.py`):**
    *   Accepts `min_lat`, `min_lon`, `max_lat`, `max_lon`.
    *   Calculates necessary tiles, downloads, and merges them using `rasterio.merge`.
*   **Processing Pipeline (`app.py`):**
    *   `POST /api/process`: Receives bounds and parameters. Runs the `DEMProcessor` and `MorphometricCalculator` logic.
    *   Returns structured JSON: Morphometric metrics, GIUH results, and **elevation data for 3D rendering**.
    *   Exports `stream_net` as a simple JSON coordinate structure for the 3D viewer.
*   **Static Serving:** Serve generated PNG plots and reports via `fastapi.staticfiles`.

## 2. Frontend: React (Vite + TailwindCSS)
*   **UI/UX:**
    *   **Sidebar:** Input fields for coordinates (with validation), threshold, and velocity.
    *   **Status Indicators:** Loading spinners for long-running processing (filling sinks, etc.).
*   **Dashboard Components:**
    *   **Metric Cards:** Quick-view of Rb, Rl, Ra, and Basin Area.
    *   **Analysis Tabs:** Switch between "Static Plots" (from the backend) and "3D Analysis".
*   **3D Visualization:**
    *   **Tool:** `Plotly.js` (React-Plotly) for a 3D Surface plot of the DEM.
    *   **Integration:** Overlay the stream network as 3D lines (z-axis = elevation + small offset) on the surface plot. Color-code lines by Strahler Order.

## 3. Visual Aesthetics
*   **Theme:** Modern dark/light toggle or a clean "Scientific Professional" look.
*   **Placeholders:** While processing, we will show "generating mesh..." animations.

## 4. Implementation Steps
1.  **Backend Setup:** Install `fastapi`, `uvicorn`. Create `app.py`.
2.  **Logic Update:** Modularize the DEM downloading to support bounding boxes.
3.  **Frontend Setup:** Initialize Vite + React project. Install Tailwind and Plotly.
4.  **Integration:** Connect Frontend forms to Backend API.
5.  **3D Development:** Build the elevation mesh + stream overlay component.

---

**Do you approve of this plan? Once approved, I will begin implementing the backend and the tile-merging logic.**
