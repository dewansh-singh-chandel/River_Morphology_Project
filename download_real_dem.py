import os
import urllib.request
import gzip
import rasterio
from rasterio.io import MemoryFile
import shutil

def download_srtm_tile_pure_python(lat, lon, output_filename="custom_dem.tif"):
    """
    Downloads the corresponding 1x1 degree SRTM tile from AWS public dataset
    based on a focal latitude and longitude.
    """
    # Determine the tile prefix
    lat_prefix = 'N' if lat >= 0 else 'S'
    lon_prefix = 'E' if lon >= 0 else 'W'
    
    # Bottom-left corner integer coords
    lat_int = int(abs(lat))
    lon_int = int(abs(lon)) + (1 if lon < 0 else 0) 
    
    # N41W123
    tile_name = f"{lat_prefix}{lat_int:02d}{lon_prefix}{lon_int:03d}"
    url = f"https://s3.amazonaws.com/elevation-tiles-prod/skadi/{lat_prefix}{lat_int:02d}/{tile_name}.hgt.gz"
    
    gz_filename = f"{tile_name}.hgt.gz"
    hgt_filename = f"{tile_name}.hgt"
    
    print(f"Fetching SRTM Tile {tile_name} from AWS...")
    print(f"URL: {url}")
    
    try:
        # Download the gzip
        urllib.request.urlretrieve(url, gz_filename)
        
        # Extract the hgt file
        print("Extracting...")
        with gzip.open(gz_filename, 'rb') as f_in:
            with open(hgt_filename, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
                
        # Convert to TIF using Rasterio
        print("Converting to GeoTIFF...")
        with rasterio.open(hgt_filename) as src:
            meta = src.meta.copy()
            meta.update(driver='GTiff')
            with rasterio.open(output_filename, 'w', **meta) as dest:
                dest.write(src.read())
        
        # Cleanup
        os.remove(gz_filename)
        os.remove(hgt_filename)
        
        print(f"Success! Saved terrain tile as {output_filename}")
        
    except Exception as e:
        print(f"Error fetching DEM: {e}")

if __name__ == "__main__":
    # Example coordinates for Mount Shasta, California
    focal_lat = 41.4
    focal_lon = -122.2
    
    out_file = os.path.join(os.getcwd(), 'shasta_dem.tif')
    download_srtm_tile_pure_python(focal_lat, focal_lon, out_file)
