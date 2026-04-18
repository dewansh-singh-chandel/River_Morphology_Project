import numpy as np
from pysheds.grid import Grid

class DEMProcessor:
    def __init__(self, dem_path):
        self.dem_path = dem_path
        self.grid = Grid.from_raster(dem_path)
        self.dem = self.grid.read_raster(dem_path)
        self.fdir = None
        self.acc = None
        self.stream_net = None
        self.stream_order_grid = None
        
    def process_dem(self):
        """Fills depressions and resolves flats to prepare DEM for flow routing."""
        print("Filling depressions...")
        flooded_dem = self.grid.fill_depressions(self.dem)
        print("Resolving flats...")
        inflated_dem = self.grid.resolve_flats(flooded_dem)
        return inflated_dem
        
    def calculate_flow(self, processed_dem):
        """Calculates flow direction and accumulation."""
        print("Calculating flow direction...")
        # using the default D8 mapping in pysheds
        self.fdir = self.grid.flowdir(processed_dem)
        
        print("Calculating flow accumulation...")
        self.acc = self.grid.accumulation(self.fdir)
        return self.fdir, self.acc
        
    def extract_drainage_network(self, acc_threshold=100):
        """
        Extracts stream network based on flow accumulation threshold and 
        returns the stream network and stream order arrays.
        """
        if self.fdir is None or self.acc is None:
            raise ValueError("Flow direction and accumulation must be calculated first.")
            
        print(f"Extracting drainage network with accumulation threshold = {acc_threshold}...")
        self.stream_net = self.grid.extract_river_network(self.fdir, self.acc > acc_threshold)
        
        print("Calculating Strahler stream order...")
        # Compute order only on cells where acc > threshold
        mask = self.acc > acc_threshold
        # Pysheds stream_order requires flow direction and a mask of the streams
        self.stream_order_grid = self.grid.stream_order(self.fdir, mask)
        # Apply mask to stream order grid
        self.stream_order_grid = np.where(mask, self.stream_order_grid, 0)
        
        return self.stream_net, self.stream_order_grid

    def get_basin_geometry(self, outlet_coords=None):
        """
        Delineate a catchment (basin) to calculate total Area.
        If outlet_coords is not given, we can estimate it from max accumulation.
        """
        if outlet_coords is None:
            print("No outlet given, estimating from max accumulation...")
            # Find the index of the maximum accumulation
            y_max, x_max = np.unravel_index(np.argmax(self.acc), self.acc.shape)
            # Find coordinates
            x, y = self.grid.affine * (x_max, y_max)
            outlet_coords = (x, y)
        
        print(f"Delineating catchment for outlet: {outlet_coords}")
        catch = self.grid.catchment(x=outlet_coords[0], y=outlet_coords[1], fdir=self.fdir, xytype='coordinate')
        
        # Calculate basin area using cell size
        dx = abs(self.grid.affine.a)
        dy = abs(self.grid.affine.e)
        cell_area = dx * dy
        basin_area = np.sum(catch) * cell_area
        return catch, basin_area

