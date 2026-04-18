import os
import sys

from dem_processor import DEMProcessor
from morphometrics import MorphometricCalculator
from giuh_model import GIUHModel
from visualization import plot_drainage_network, plot_accumulation, plot_hydrograph, plot_stream_order

def main():
    # --- Configuration ---
    # Please replace 'sample_dem.tif' with the path to your actual DEM file.
    dem_file = "shasta_dem.tif" 
    acc_threshold = 500      # Minimum accumulation cells to formulate a stream
    velocity = 1           # Estimated stream velocity in m/s
    
    print("="*60)
    print(" Automated Morphometric Characterization & GIUH Assessment ")
    print("="*60)
    
    if not os.path.exists(dem_file):
        print(f"Error: Could not find '{dem_file}'.")
        print("Please place a valid DEM file in the repository or update 'dem_file' variable.")
        sys.exit(1)
        
    # Create an output directory for plots based on the DEM filename
    dem_basename = os.path.splitext(os.path.basename(dem_file))[0]
    output_dir = os.path.join("plots", dem_basename)
    report_dir = os.path.join("reports", dem_basename)
    
    if not os.path.exists(output_dir):
        os.makedirs(output_dir)
    if not os.path.exists(report_dir):
        os.makedirs(report_dir)
        
    print(f"Plots will be saved to: {output_dir}")
    print(f"Reports will be saved to: {report_dir}")

    try:
        # Phase 1: Pattern Identification & Network Extraction
        print("\n--- PHASE 1: DEM Processing & Network Extraction ---")
        processor = DEMProcessor(dem_file)
        
        # Fill sinks, resolve flats
        processed_dem = processor.process_dem()
        
        # Flow calc
        fdir, acc = processor.calculate_flow(processed_dem)
        
        # Extract network
        stream_net, stream_order = processor.extract_drainage_network(acc_threshold=acc_threshold)
        
        # Extents for plotting
        extent = processor.grid.extent
        
        # Delineate basin (estimating outlet internally)
        basin_mask, raw_basin_area = processor.get_basin_geometry()
        
        print("\nPhase 1 Complete. Saving initial plots...")
        plot_accumulation(acc, extent, output_dir=output_dir)
        plot_stream_order(stream_order, extent, output_dir=output_dir)
        plot_drainage_network(processor.dem, stream_net, extent, output_dir=output_dir)
        
        # Phase 2: Morphometric Characterization
        print("\n--- PHASE 2: Morphometric Characterization ---")
        # Cell size (dx)
        cell_size = abs(processor.grid.affine.a)
        
        # If cell size is in degrees, convert to approximately meters
        if cell_size < 1.0:
            print("Detected unprojected DEM. Converting cell size from degrees to meters...")
            cell_size = cell_size * 111320.0
        
        calculator = MorphometricCalculator(fdir, acc, stream_order, cell_size)
        metrics = calculator.calculate_metrics()
        print("\nMorphometric Report:")
        print(calculator.report())
        
        # Phase 3: GIUH Assessment
        print("\n--- PHASE 3: GIUH Assessment ---")
        Rb = metrics['Rb']
        Rl = metrics['Rl']
        Ra = metrics['Ra']
        L_omega = metrics['L_Omega'] # Mean length of highest order in meters
        basin_area_sqm = metrics['basin_area']
        
        giuh = GIUHModel(Rb, Rl, Ra, L_omega, basin_area_sqm, velocity=velocity)
        giuh.calculate_giuh_parameters()
        
        t, q = giuh.generate_hydrograph(dt=0.25)
        
        print("\nPhase 3 Complete. Generating hydrograph plot...")
        plot_hydrograph(t, q, output_dir=output_dir)
        
        # Write all results to the textual report
        report_path = os.path.join(report_dir, f"morphometric_summary_accumulation_threshold_{acc_threshold}_stream_velocity_{velocity}.txt")
        with open(report_path, 'w') as f:
            f.write("="*50 + "\n")
            f.write(" AUTOMATED MORPHOMETRIC & GIUH REPORT\n")
            f.write("="*50 + "\n\n")
            
            f.write(f"Input DEM: {dem_file}\n")
            f.write(f"Accumulation Threshold: {acc_threshold} cells\n")
            f.write(f"Estimated Channel Velocity: {velocity} m/s\n\n")
            
            f.write("--- Morphometric Parameters ---\n")
            f.write(f"Rb (Bifurcation Ratio): {metrics['Rb']:.2f}\n")
            f.write(f"Rl (Length Ratio): {metrics['Rl']:.2f}\n")
            f.write(f"Ra (Area Ratio): {metrics['Ra']:.2f}\n")
            f.write(f"Drainage Density: {calculator.drainage_density:.6f} m^-1\n")
            f.write(f"Stream Frequency: {calculator.stream_frequency:.6f} m^-2\n\n")
            
            f.write("--- Stream Network Analysis ---\n")
            f.write(calculator.report() + "\n\n")
            
            f.write("--- GIUH Parameters ---\n")
            f.write(f"Time to Peak (tp): {giuh.tp:.3f} hours\n")
            f.write(f"Peak discharge (qp): {giuh.qp:.3f} hr^-1\n")
            f.write(f"Time Base (tb): {giuh.tb:.3f} hours\n")
            
        print(f"\nFull processing complete!")
        print(f" - Plots saved to '{output_dir}'")
        print(f" - Text report saved to '{report_path}'")
        
    except Exception as e:
        print(f"\nAn error occurred during processing: {e}")
        raise

if __name__ == "__main__":
    main()
