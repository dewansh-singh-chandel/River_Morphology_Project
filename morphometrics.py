import numpy as np

class MorphometricCalculator:
    def __init__(self, fdir, acc, stream_order_grid, cell_size):
        self.fdir = fdir
        self.acc = acc
        self.stream_order = stream_order_grid
        self.cell_size = cell_size
        
        # We will compute these metrics
        self.Nw = {}  # Number of streams of order w
        self.Lw_total = {} # Total length of streams of order w
        self.Lw_mean = {} # Mean length of streams of order w
        self.Aw_mean = {} # Mean drainage area of streams of order w
        
        self.Rb = None # Bifurcation ratio
        self.Rl = None # Length ratio
        self.Ra = None # Area ratio
        self.drainage_density = None
        self.stream_frequency = None
        self.basin_area = None

    def _get_downstream_indices(self, r, c, d8_dir):
        """Map D8 directions to downstream offsets."""
        # Pysheds default D8 mapping: 
        # North: 64, Northeast: 128, East: 1, Southeast: 2, 
        # South: 4, Southwest: 8, West: 16, Northwest: 32
        dir_map = {
            64: (-1, 0),
            128: (-1, 1),
            1: (0, 1),
            2: (1, 1),
            4: (1, 0),
            8: (1, -1),
            16: (0, -1),
            32: (-1, -1)
        }
        dr, dc = dir_map.get(d8_dir, (0, 0))
        return r + dr, c + dc

    def calculate_metrics(self):
        print("Calculating morphometric metrics...")
        max_order = int(np.max(self.stream_order))
        
        Nw = {w: 0 for w in range(1, max_order + 1)}
        Aw_sum = {w: 0 for w in range(1, max_order + 1)}
        
        # Precompute downstream orders
        # To avoid slow python loops, we can use vectorized operations
        # However, for simplicity and correctness without strict boundary checks in numpy, 
        # let's do a fast localized loop or shifted array approach.
        
        # Shifted arrays based on pysheds standard D8
        # We'll create an array of "downstream order"
        shifted_orders = np.zeros_like(self.stream_order)
        
        # Map values
        # We can extract indices
        rows, cols = np.where(self.stream_order > 0)
        
        for r, c in zip(rows, cols):
            direction = self.fdir[r, c]
            dr, dc = self._get_downstream_indices(r, c, direction)
            
            # Check bounds
            if 0 <= dr < self.stream_order.shape[0] and 0 <= dc < self.stream_order.shape[1]:
                down_order = self.stream_order[dr, dc]
            else:
                down_order = -1 # flows out of bounds
                
            w = int(self.stream_order[r, c])
            
            if down_order > w or down_order == -1 or down_order == 0:
                # This is the outlet of a stream segment of order w
                Nw[w] += 1
                # Accumulation value at this outlet represents the drainage area
                # Convert accumulation count to area
                Aw_sum[w] += self.acc[r, c] * (self.cell_size ** 2)

        # Handle the highest order (main basin outlet)
        # In a perfect dendritic network, maximum order has exactly 1 segment
        Nw[max_order] = 1 
        # Overwrite area for max_order to the maximum accumulation found within the stream network
        Aw_sum[max_order] = np.max(self.acc[self.stream_order > 0]) * (self.cell_size ** 2)

        self.Nw = Nw
        
        for w in range(1, max_order + 1):
            pixels_w = np.sum(self.stream_order == w)
            self.Lw_total[w] = pixels_w * self.cell_size
            self.Lw_mean[w] = self.Lw_total[w] / max(self.Nw[w], 1)
            self.Aw_mean[w] = Aw_sum[w] / max(self.Nw[w], 1)

        # Horton's Laws typically evaluated by regression, or simply taking mean of ratios
        Rb_list = [self.Nw[w] / max(self.Nw[w+1], 1) for w in range(1, max_order)]
        Rl_list = [self.Lw_mean[w+1] / max(self.Lw_mean[w], 1e-6) for w in range(1, max_order)]
        Ra_list = [self.Aw_mean[w+1] / max(self.Aw_mean[w], 1e-6) for w in range(1, max_order)]

        self.Rb = np.mean(Rb_list) if Rb_list else 1.0
        self.Rl = np.mean(Rl_list) if Rl_list else 1.0
        self.Ra = np.mean(Ra_list) if Ra_list else 1.0
        
        total_length = sum(self.Lw_total.values())
        self.basin_area = Aw_sum[max_order]
        total_streams = sum(self.Nw.values())
        
        self.drainage_density = total_length / self.basin_area if self.basin_area > 0 else 0
        self.stream_frequency = total_streams / self.basin_area if self.basin_area > 0 else 0
        
        print(f"Morphometrics Calculated:")
        print(f"Rb (Bifurcation Ratio): {self.Rb:.2f}")
        print(f"Rl (Length Ratio): {self.Rl:.2f}")
        print(f"Ra (Area Ratio): {self.Ra:.2f}")
        print(f"Drainage Density: {self.drainage_density:.6f} m^-1")
        print(f"Stream Frequency: {self.stream_frequency:.6f} m^-2")
        
        return {
            'Rb': self.Rb,
            'Rl': self.Rl,
            'Ra': self.Ra,
            'L_Omega': self.Lw_mean[max_order],
            'basin_area': self.basin_area,
            'Nw': self.Nw,
            'Lw_mean': self.Lw_mean,
            'Aw_mean': self.Aw_mean
        }
    
    def report(self):
        return (f"Order   Count   Mean Length(m)   Mean Area(m^2)\n" +
                "\n".join([f"{w:5d}   {self.Nw.get(w,0):5d}   {self.Lw_mean.get(w,0):14.2f}   {self.Aw_mean.get(w,0):14.2f}" 
                           for w in sorted(self.Nw.keys())]))
