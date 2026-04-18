import os
import io
import json
import numpy as np
from fastapi import FastAPI, UploadFile, File, Form, HTTPException
from fastapi.middleware.cors import CORSMiddleware
from fastapi.staticfiles import StaticFiles
from fastapi.responses import JSONResponse
import aiofiles

from dem_processor import DEMProcessor
from morphometrics import MorphometricCalculator
from giuh_model import GIUHModel
from visualization import plot_drainage_network, plot_accumulation, plot_hydrograph, plot_stream_order

app = FastAPI(title="River Modeling API")

# Update CORS for local frontend
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Ensure directories exist
os.makedirs("plots", exist_ok=True)
os.makedirs("reports", exist_ok=True)
os.makedirs("uploads", exist_ok=True)

app.mount("/plots", StaticFiles(directory="plots"), name="plots")
app.mount("/reports", StaticFiles(directory="reports"), name="reports")

# In-memory storage for 3D data (in a real app, save to file/db)
_3d_data_cache = {}

@app.post("/api/upload")
async def upload_dem(
    file: UploadFile = File(...),
    acc_threshold: int = Form(500),
    velocity: float = Form(1.0)
):
    if not file.filename.endswith('.tif'):
        raise HTTPException(status_code=400, detail="Only .tif files are supported")
    
    file_location = f"uploads/{file.filename}"
    async with aiofiles.open(file_location, 'wb') as out_file:
        content = await file.read()
        await out_file.write(content)

    basename = os.path.splitext(file.filename)[0]
    output_dir = os.path.join("plots", basename)
    report_dir = os.path.join("reports", basename)
    
    os.makedirs(output_dir, exist_ok=True)
    os.makedirs(report_dir, exist_ok=True)
    
    try:
        # Phase 1: Processing
        processor = DEMProcessor(file_location)
        processed_dem = processor.process_dem()
        fdir, acc = processor.calculate_flow(processed_dem)
        stream_net, stream_order = processor.extract_drainage_network(acc_threshold=acc_threshold)
        extent = processor.grid.extent
        
        # Save plots
        plot_accumulation(acc, extent, output_dir=output_dir)
        plot_stream_order(stream_order, extent, output_dir=output_dir)
        plot_drainage_network(processor.dem, stream_net, extent, output_dir=output_dir)
        
        # Phase 2: Morphometrics
        cell_size = abs(processor.grid.affine.a)
        if cell_size < 1.0:
            cell_size = cell_size * 111320.0
            
        calculator = MorphometricCalculator(fdir, acc, stream_order, cell_size)
        metrics = calculator.calculate_metrics()
        
        # Phase 3: GIUH
        giuh = GIUHModel(
            metrics['Rb'], metrics['Rl'], metrics['Ra'], 
            metrics['L_Omega'], metrics['basin_area'], 
            velocity=velocity
        )
        giuh.calculate_giuh_parameters()
        t, q = giuh.generate_hydrograph(dt=0.25)
        plot_hydrograph(t, q, output_dir=output_dir)
        
        # Prepare 3D Data for later viewing
        # Downsample the DEM to avoid giant payload (target ~ 100-200 on largest dimension)
        max_dim = max(processor.dem.shape)
        step = max(1, max_dim // 150)
        z_data = processor.dem[::step, ::step]
        # Replace no-data or negatives with NaN for plotting
        z_data = np.where(z_data < -9000, np.nan, z_data)
        
        # We need X, Y coordinates for the grid to overlay the streams properly
        ny, nx = z_data.shape
        y_indices, x_indices = np.mgrid[0:ny*step:step, 0:nx*step:step]
        
        # Use affine transform to get true coordinates arrays
        # grid.affine expects (col, row)
        true_x, true_y = processor.grid.affine * (x_indices, y_indices)
        
        _3d_data_cache[basename] = {
            "x": true_x.tolist(),
            "y": true_y.tolist(),
            "z": z_data.tolist(),
            "streams": stream_net  # This is a FeatureCollection from pysheds
        }
        
        def sanitize_for_json(obj):
             if isinstance(obj, dict):
                 return {k: sanitize_for_json(v) for k, v in obj.items()}
             elif hasattr(obj, 'item'):
                 return obj.item()
             return obj
             
        clean_metrics = sanitize_for_json(metrics)
        
        return JSONResponse(content={
            "status": "success",
            "basename": basename,
            "metrics": clean_metrics,
            "giuh": {
                "tp": float(giuh.tp),
                "qp": float(giuh.qp),
                "tb": float(giuh.tb)
            },
            "plots": {
                "accumulation": f"/plots/{basename}/accumulation.png",
                "stream_order": f"/plots/{basename}/stream_order.png",
                "drainage_network": f"/plots/{basename}/drainage_network.png",
                "hydrograph": f"/plots/{basename}/giuh_plot.png"
            }
        })
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=str(e))

@app.get("/api/3d/{basename}")
def get_3d_data(basename: str):
    if basename in _3d_data_cache:
        # Pysheds stream_net may have non-serializable dict types if not handled
        import ast
        try:
             # Just in case json serialization fails natively
             data = _3d_data_cache[basename]
             return data
        except Exception as e:
             return {"error": "Failed to serialize dictionary"}
    raise HTTPException(status_code=404, detail="3D data not found for this identifier")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000)
