import React, { useState } from 'react';
import axios from 'axios';
import { Upload, Activity, Maximize, Droplets, Map, AlignLeft } from 'lucide-react';
import TerrainViewer3D from './components/TerrainViewer3D';

const API_BASE_URL = "http://localhost:8000";

function App() {
  const [file, setFile] = useState(null);
  const [accThresh, setAccThresh] = useState(500);
  const [velocity, setVelocity] = useState(1.0);
  const [loading, setLoading] = useState(false);
  const [error, setError] = useState('');
  
  const [resultData, setResultData] = useState(null);
  const [activeTab, setActiveTab] = useState('3d'); // '3d' or 'static'
  const [data3D, setData3D] = useState(null);

  const handleUpload = async (e) => {
    e.preventDefault();
    if (!file) {
      setError("Please select a DEM file.");
      return;
    }

    setLoading(true);
    setError('');
    
    const formData = new FormData();
    formData.append('file', file);
    formData.append('acc_threshold', accThresh);
    formData.append('velocity', velocity);

    try {
      // 1. Process
      let response = await axios.post(`${API_BASE_URL}/api/upload`, formData, {
        headers: { 'Content-Type': 'multipart/form-data' }
      });
      
      setResultData(response.data);
      
      // 2. Fetch 3D Data
      let response3D = await axios.get(`${API_BASE_URL}/api/3d/${response.data.basename}`);
      setData3D(response3D.data);
      
    } catch (err) {
      console.error(err);
      setError(err?.response?.data?.detail || "An error occurred during processing.");
    } finally {
      setLoading(false);
    }
  };

  const tabs = [
    { id: '3d', label: 'Interactive 3D Viewer' },
    { id: 'stats', label: 'Stream Statistics' },
    { id: 'static', label: 'Static Plots' }
  ];

  return (
    <div className="min-h-screen p-6 grid grid-cols-12 gap-6 bg-[#0f172a] text-slate-100 font-sans">
      
      {/* Sidebar Control Panel */}
      <div className="col-span-12 md:col-span-3 flex flex-col gap-6">
        <div className="glass-card p-6 rounded-2xl border border-slate-700/50 relative overflow-hidden">
           <div className="absolute top-0 right-0 p-4 opacity-5 pointer-events-none">
             <Map size={120} />
           </div>
           <h1 className="text-2xl font-bold mb-2 bg-gradient-to-r from-blue-400 to-indigo-400 bg-clip-text text-transparent relative z-10">
             GeoMorph.ai
           </h1>
           <p className="text-sm text-slate-400 mb-6 relative z-10">
             Automated Watershed & GIUH Assessment
           </p>
           
           <form onSubmit={handleUpload} className="flex flex-col gap-4 relative z-10">
              <div className="flex flex-col gap-1">
                 <label className="text-xs font-semibold text-slate-300">DEM Upload (.tif)</label>
                 <input 
                   type="file" 
                   accept=".tif,.tiff" 
                   onChange={(e) => setFile(e.target.files[0])}
                   className="block w-full text-sm text-slate-400 file:mr-4 file:py-2 file:px-4 file:rounded-xl file:border-0 file:text-sm file:font-semibold file:bg-blue-500/10 file:text-blue-400 hover:file:bg-blue-500/20 cursor-pointer"
                 />
              </div>
              
              <div className="flex flex-col gap-1">
                 <label className="text-xs font-semibold text-slate-300">Accumulation Threshold</label>
                 <input 
                   type="number" 
                   value={accThresh} 
                   onChange={(e) => setAccThresh(parseInt(e.target.value))}
                   className="bg-slate-800/50 border border-slate-700 rounded-xl px-4 py-2 text-sm focus:outline-none focus:border-blue-500 transition-colors"
                 />
              </div>

              <div className="flex flex-col gap-1">
                 <label className="text-xs font-semibold text-slate-300">Stream Velocity (m/s)</label>
                 <input 
                   type="number" 
                   step="0.1"
                   value={velocity} 
                   onChange={(e) => setVelocity(parseFloat(e.target.value))}
                   className="bg-slate-800/50 border border-slate-700 rounded-xl px-4 py-2 text-sm focus:outline-none focus:border-blue-500 transition-colors"
                 />
              </div>
              
              <button 
                type="submit" 
                disabled={loading}
                className="mt-4 flex items-center justify-center gap-2 bg-blue-600 hover:bg-blue-500 text-white py-3 rounded-xl font-medium transition-all shadow-[0_0_20px_rgba(37,99,235,0.2)] disabled:opacity-50 disabled:cursor-not-allowed"
              >
                {loading ? (
                    <span className="flex items-center gap-2">
                        <svg className="animate-spin h-5 w-5 text-white" fill="none" viewBox="0 0 24 24">
                          <circle className="opacity-25" cx="12" cy="12" r="10" stroke="currentColor" strokeWidth="4"></circle>
                          <path className="opacity-75" fill="currentColor" d="M4 12a8 8 0 018-8V0C5.373 0 0 5.373 0 12h4zm2 5.291A7.962 7.962 0 014 12H0c0 3.042 1.135 5.824 3 7.938l3-2.647z"></path>
                        </svg>
                        Processing...
                    </span>
                ) : (
                    <><Upload size={18} /> Analyze Basin</>
                )}
              </button>
              
              {error && <div className="text-red-400 text-xs mt-2 p-2 bg-red-900/20 rounded-lg">{error}</div>}
           </form>
        </div>
      </div>

      {/* Main Dashboard Area */}
      <div className="col-span-12 md:col-span-9 flex flex-col gap-6">
         {/* Metrics Row */}
         <div className="grid grid-cols-2 md:grid-cols-4 gap-4">
            <MetricCard 
              icon={<AlignLeft size={20} className="text-indigo-400" />} 
              label="Bifurcation Ratio (Rb)" 
              value={resultData?.metrics?.Rb?.toFixed(2) || "-"} 
            />
            <MetricCard 
              icon={<Maximize size={20} className="text-emerald-400" />} 
              label="Area Ratio (Ra)" 
              value={resultData?.metrics?.Ra?.toFixed(2) || "-"} 
            />
            <MetricCard 
              icon={<Map size={20} className="text-amber-400" />} 
              label="Basin Area" 
              value={resultData ? `${(resultData.metrics.basin_area / 1000000).toFixed(2)} km²` : "-"} 
            />
            <MetricCard 
              icon={<Droplets size={20} className="text-cyan-400" />} 
              label="Peak Q (GIUH)" 
              value={resultData?.giuh?.qp?.toFixed(3) || "-"} 
              unit="hr⁻¹"
            />
         </div>

         {/* Visualization Area */}
         <div className="glass-card flex-1 rounded-2xl flex flex-col overflow-hidden min-h-[500px]">
            <div className="flex border-b border-slate-700/50 bg-slate-800/30">
               {tabs.map(t => (
                  <button 
                    key={t.id}
                    onClick={() => setActiveTab(t.id)}
                    className={`px-6 py-4 text-sm font-medium transition-colors border-b-2 ${activeTab === t.id ? 'border-blue-500 text-blue-400 bg-blue-500/5' : 'border-transparent text-slate-400 hover:text-slate-200 hover:bg-slate-700/30'}`}
                  >
                    {t.label}
                  </button>
               ))}
            </div>
            
            <div className="flex-1 p-2 relative bg-black/20">
               {!resultData && !loading && (
                 <div className="absolute inset-0 flex flex-col items-center justify-center text-slate-500 gap-4">
                    <Activity size={48} className="opacity-20" />
                    <p>Upload a DEM to generate interactive geomorphology structures.</p>
                 </div>
               )}
               
               {loading && (
                 <div className="absolute inset-0 flex items-center justify-center">
                    <div className="flex flex-col items-center gap-4 text-slate-400">
                        <div className="w-10 h-10 border-4 border-blue-500/30 border-t-blue-500 rounded-full animate-spin"></div>
                        Generating 3D Network Models...
                    </div>
                 </div>
               )}

               {resultData && !loading && activeTab === '3d' && (
                  <TerrainViewer3D data={data3D} />
               )}

               {resultData && !loading && activeTab === 'stats' && (
                  <div className="p-6 h-full overflow-y-auto">
                      <h2 className="text-xl font-bold mb-4 text-slate-200">Stream Network Analysis</h2>
                      <div className="overflow-x-auto rounded-xl border border-slate-700/50 glass-card">
                        <table className="w-full text-left text-sm text-slate-300">
                          <thead className="text-xs uppercase bg-slate-800/80 text-slate-400 border-b border-slate-700/50">
                             <tr>
                               <th className="px-6 py-4">Strahler Order</th>
                               <th className="px-6 py-4">Stream Count</th>
                               <th className="px-6 py-4">Mean Length (m)</th>
                               <th className="px-6 py-4">Mean Area (m²)</th>
                             </tr>
                          </thead>
                          <tbody>
                            {Object.keys(resultData.metrics.Nw).sort((a,b) => parseInt(a) - parseInt(b)).map(w => (
                               <tr key={w} className="border-b border-slate-700/30 bg-slate-900/40 hover:bg-slate-800/60 transition-colors">
                                 <td className="px-6 py-4 font-bold text-blue-400">{w}</td>
                                 <td className="px-6 py-4">{resultData.metrics.Nw[w] || 0}</td>
                                 <td className="px-6 py-4">{resultData.metrics.Lw_mean[w] ? resultData.metrics.Lw_mean[w].toFixed(2) : "0.00"}</td>
                                 <td className="px-6 py-4">{resultData.metrics.Aw_mean[w] ? resultData.metrics.Aw_mean[w].toFixed(2) : "0.00"}</td>
                               </tr>
                            ))}
                          </tbody>
                        </table>
                      </div>
                  </div>
               )}

               {resultData && !loading && activeTab === 'static' && (
                  <div className="p-4 grid grid-cols-2 gap-4 h-full overflow-y-auto">
                     <PlotCard title="Drainage Network" src={`${API_BASE_URL}${resultData.plots.drainage_network}`} />
                     <PlotCard title="Stream Order" src={`${API_BASE_URL}${resultData.plots.stream_order}`} />
                     <PlotCard title="Flow Accumulation" src={`${API_BASE_URL}${resultData.plots.accumulation}`} />
                     <PlotCard title="GIUH Hydrograph" src={`${API_BASE_URL}${resultData.plots.hydrograph}`} />
                  </div>
               )}
            </div>
         </div>
      </div>
    </div>
  );
}

function MetricCard({ icon, label, value, unit = "" }) {
  return (
    <div className="glass-card rounded-xl p-5 flex items-center gap-4 border border-slate-700/50 hover:bg-slate-800/40 transition-colors">
       <div className="p-3 bg-slate-800/80 rounded-lg shadow-inner">
         {icon}
       </div>
       <div>
         <p className="text-xs text-slate-400 font-medium">{label}</p>
         <h2 className="text-xl font-bold text-slate-100">{value} <span className="text-sm font-normal text-slate-500">{unit}</span></h2>
       </div>
    </div>
  );
}

function PlotCard({ title, src }) {
  return (
    <div className="flex flex-col gap-2 glass-card p-2 rounded-xl">
       <div className="px-2 pt-2 text-sm font-medium text-slate-300">{title}</div>
       <div className="flex-1 rounded-lg overflow-hidden bg-white/5 flex items-center justify-center min-h-[250px]">
         <img src={src} alt={title} className="max-w-full max-h-[300px] object-contain mix-blend-screen" />
       </div>
    </div>
  )
}

export default App;
