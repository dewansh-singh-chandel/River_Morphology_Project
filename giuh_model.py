import numpy as np

class GIUHModel:
    def __init__(self, Rb, Rl, Ra, L_omega, basin_area, velocity=1.0):
        """
        Initializes GIUH Model based on morphometric parameters.
        :param Rb: Bifurcation ratio
        :param Rl: Length ratio
        :param Ra: Area ratio
        :param L_omega: Length of the highest-order stream (L_omega) in kilometers
        :param basin_area: Total basin area in square kilometers
        :param velocity: Geomorphodynamic velocity in m/s (default 1.0)
        """
        self.Rb = Rb
        self.Rl = Rl
        self.Ra = Ra
        
        # Convert L_omega from m to km if it's large (assuming it was in meters if > 1000)
        if L_omega > 1000:
            self.L_omega = L_omega / 1000.0
        else:
            self.L_omega = L_omega
            
        # Convert area to km^2
        if basin_area > 1e6:
            self.basin_area = basin_area / 1e6
        else:
            self.basin_area = basin_area
            
        self.velocity = velocity
        
        self.qp = None
        self.tp = None
        self.tb = None
        
    def calculate_giuh_parameters(self):
        """
        Calculate Peak Discharge (qp) and Time to Peak (tp)
        using the Rodriguez-Iturbe and Valdes (1979) empirical formulation.
        qp units: hr^-1
        tp units: hr
        """
        # tp = 0.44 * (L_omega / v) * (Rb / Ra)^0.55 * Rl^-0.38
        # Make sure v is treated appropriately. Often empirical v is in m/s but formula 
        # converts internally, or formula expects m/s and L in km.
        # Assuming v=m/s and L_omega=km gives tp in hours (standard interpretation).
        self.tp = 0.44 * (self.L_omega / self.velocity) * ((self.Rb / self.Ra) ** 0.55) * (self.Rl ** -0.38)
        
        # qp = 1.31 * Rl^0.43 * v / L_omega
        self.qp = 1.31 * (self.Rl ** 0.43) * self.velocity / self.L_omega
        
        # base time tb for a triangular hydrograph ensuring area = 1
        # area = 0.5 * tb * qp = 1 => tb = 2 / qp
        self.tb = 2.0 / self.qp
        
        print("GIUH Parameters Calculated:")
        print(f"Time to Peak (tp): {self.tp:.3f} hours")
        print(f"Peak discharge (qp): {self.qp:.3f} hr^-1")
        print(f"Time Base (tb): {self.tb:.3f} hours")
        
        return self.qp, self.tp, self.tb
        
    def generate_hydrograph(self, dt=0.5):
        """
        Generates a synthetic triangular hydrograph.
        Returns time array (hours) and expected discharge array.
        """
        if self.tb is None:
            self.calculate_giuh_parameters()
            
        t = np.arange(0, self.tb + dt, dt)
        q = np.zeros_like(t)
        
        for i, time in enumerate(t):
            if time <= self.tp:
                q[i] = self.qp * (time / self.tp)
            elif time <= self.tb:
                q[i] = self.qp * (1 - (time - self.tp) / (self.tb - self.tp))
            else:
                q[i] = 0
                
        return t, q
