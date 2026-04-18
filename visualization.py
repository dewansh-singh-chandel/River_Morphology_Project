import matplotlib.pyplot as plt
import numpy as np
import os
import seaborn as sns

# Set premium, modern aesthetic
sns.set_theme(style="whitegrid", palette="muted")
sns.set_context("notebook", font_scale=1.1)
def plot_hydrograph(t, q, output_dir='.', title="Geomorphological Instantaneous Unit Hydrograph (GIUH)"):
    """
    Plots the generated unit hydrograph with seaborn aesthetics.
    """
    fig, ax = plt.subplots(figsize=(10, 6))
    
    # Modern filled line plot
    sns.lineplot(x=t, y=q, color='#2c3e50', linewidth=3, ax=ax, label='Synthetic GIUH')
    ax.fill_between(t, q, alpha=0.3, color='#3498db')
    
    ax.set_xlabel('Time (hours)', fontsize=13, fontweight='bold', color='#333333')
    ax.set_ylabel('Discharge (hr$^{-1}$)', fontsize=13, fontweight='bold', color='#333333')
    ax.set_title(title, fontsize=16, fontweight='bold', pad=15)
    
    # Grid enhancements
    ax.grid(True, linestyle='--', linewidth=0.7, alpha=0.6, color='#bdc3c7')
    ax.legend(fontsize=12, frameon=True, shadow=True)
    sns.despine(left=True, bottom=True)
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'giuh_plot.png'), dpi=300)
    plt.close()

def plot_drainage_network(dem, stream_net, extent, output_dir='.', title="Drainage Network"):
    """
    Plots the drainage network over the DEM using premium colormaps.
    """
    fig, ax = plt.subplots(figsize=(12, 10))
    
    # Plot DEM background using a grayscale terrain to let streams pop out
    im = ax.imshow(dem, extent=extent, cmap='gray', alpha=0.6)
    cbar = plt.colorbar(im, ax=ax, shrink=0.7, pad=0.03)
    cbar.set_label('Elevation (m)', fontsize=12, fontweight='bold')
    
    # Plot extracted stream geometries in a vibrant contrasting color
    if isinstance(stream_net, dict) and 'features' in stream_net:
        features = stream_net['features']
    else:
        features = stream_net
        
    for feature in features:
        coords = np.asarray(feature['geometry']['coordinates'])
        ax.plot(coords[:, 0], coords[:, 1], color='#e74c3c', linewidth=1.5, solid_capstyle='round')
        
    ax.set_title(title, fontsize=16, fontweight='bold', pad=15)
    ax.set_xlabel('Longitude', fontsize=12, fontweight='bold')
    ax.set_ylabel('Latitude', fontsize=12, fontweight='bold')
    
    sns.despine()
    ax.grid(False)
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'drainage_network.png'), dpi=300)
    plt.close()

def plot_accumulation(acc, extent, output_dir='.'):
    """
    Plots the flow accumulation log scaled individually.
    """
    fig, ax = plt.subplots(figsize=(12, 10))
    # Log scale is usually better to visualize accumulation
    acc_log = np.where(acc > 0, np.log10(acc), 0)
    
    # Use modern magma colormap for isolated accumulation visually
    im = ax.imshow(acc_log, extent=extent, cmap='magma', alpha=0.9)
    cbar = plt.colorbar(im, ax=ax, shrink=0.7, pad=0.03)
    cbar.set_label('Log10(Flow Accumulation)', fontsize=12, fontweight='bold')
    
    ax.set_title("Log Flow Accumulation", fontsize=16, fontweight='bold', pad=15)
        
    ax.set_xlabel('Longitude', fontsize=12, fontweight='bold')
    ax.set_ylabel('Latitude', fontsize=12, fontweight='bold')
    
    sns.despine()
    ax.grid(False)
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'accumulation.png'), dpi=300)
    plt.close()

def plot_stream_order(stream_order, extent, output_dir='.'):
    """
    Plots isolated discrete Strahler stream orders.
    """
    fig, ax = plt.subplots(figsize=(12, 10))
    
    # Overlay stream order using a highly contrasting color palette
    masked_order = np.ma.masked_where(stream_order == 0, stream_order)
    im = ax.imshow(masked_order, extent=extent, cmap='jet', alpha=1.0)
    cbar = plt.colorbar(im, ax=ax, shrink=0.7, pad=0.03)
    cbar.set_label('Strahler Stream Order', fontsize=12, fontweight='bold')
    
    ax.set_title("Strahler Stream Order Configuration", fontsize=16, fontweight='bold', pad=15)
        
    ax.set_xlabel('Longitude', fontsize=12, fontweight='bold')
    ax.set_ylabel('Latitude', fontsize=12, fontweight='bold')
    
    sns.despine()
    ax.grid(False)
    
    plt.tight_layout()
    plt.savefig(os.path.join(output_dir, 'stream_order.png'), dpi=300)
    plt.close()
