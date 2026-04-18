import React, { useMemo } from 'react';
import Plot from 'react-plotly.js';

export default function TerrainViewer3D({ data }) {
  const plotData = useMemo(() => {
    if (!data) return [];
    
    // 1. Terrain Surface
    const surfaceData = {
      z: data.z,
      x: data.x,
      y: data.y,
      type: 'surface',
      colorscale: 'Earth',
      showscale: false,
      opacity: 0.9,
      contours: {
          z: { show: true, usecolormap: true, highlightcolor: "limegreen", project: { z: true } }
      }
    };
    
    const traces = [surfaceData];
    
    // 2. Stream Lines (Overlay)
    // data.streams is a GeoJSON-like dict: { type: "FeatureCollection", features: [{geometry: { coordinates: [[x,y],...]}}] }
    // We need to map [x,y] back to the Z matrix to place the line on the surface.
    // To simplify and ensure performance, we will map streams as 3d lines right ABOVE the terrain.
    // Assuming data.x and data.y are 2D grids, we can find boundaries.
    
    if (data.streams && data.streams.features) {
       // very simple bounding box and resolution to estimate Z index
       const minX = data.x[0][0];
       const maxX = data.x[0][data.x[0].length - 1];
       const minY = data.y[0][0]; // Assuming regular grid
       const maxY = data.y[data.y.length - 1][0];
       
       const xRes= (maxX - minX) / (data.x[0].length - 1);
       const yRes= (maxY - minY) / (data.y.length - 1);
       
       const getZ = (x, y) => {
           let r = Math.round((y - minY) / yRes);
           let c = Math.round((x - minX) / xRes);
           if(r >= 0 && r < data.z.length && c >= 0 && c < data.z[0].length) {
               return (data.z[r][c] || 0) + 10; // offset by 10m so it floats visibly
           }
           return 0;
       }

       data.streams.features.forEach((feat, i) => {
           if (feat.geometry && feat.geometry.type === "LineString") {
               let lx = [];
               let ly = [];
               let lz = [];
               feat.geometry.coordinates.forEach(coord => {
                   lx.push(coord[0]);
                   ly.push(coord[1]);
                   lz.push(getZ(coord[0], coord[1]));
               });
               
               traces.push({
                   type: 'scatter3d',
                   mode: 'lines',
                   x: lx,
                   y: ly,
                   z: lz,
                   line: {
                       color: '#00ffff', // Cyan network
                       width: 4
                   },
                   hoverinfo: 'none',
                   showlegend: false
               });
           }
       });
    }

    return traces;
  }, [data]);

  if (!data) return null;

  return (
    <div className="w-full h-full relative">
      <Plot
        data={plotData}
        layout={{
            autosize: true,
            margin: { l: 0, r: 0, b: 0, t: 0 },
            paper_bgcolor: 'rgba(0,0,0,0)',
            plot_bgcolor: 'rgba(0,0,0,0)',
            scene: {
                xaxis: { showgrid: false, zeroline: false, visible: false },
                yaxis: { showgrid: false, zeroline: false, visible: false },
                zaxis: { showgrid: true, gridcolor: '#334155', title: 'Elevation (m)' },
                camera: {
                    eye: { x: 1.5, y: 1.5, z: 1.2 }
                }
            }
        }}
        useResizeHandler={true}
        style={{ width: '100%', height: '100%', minHeight: '500px' }}
      />
    </div>
  );
}
