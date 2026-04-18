import os
import urllib.request
import gzip
import rasterio
from rasterio.merge import merge
import shutil
import math

def get_tile_name(lat, lon):
    lat_prefix = 'N' if lat >= 0 else 'S'
    lon_prefix = 'E' if lon >= 0 else 'W'
    lat_int = int(abs(math.floor(lat)))
    lon_int = int(abs(math.floor(lon)))
    return f"{lat_prefix}{lat_int:02d}{lon_prefix}{lon_int:03d}"

def download_tile(tile_name, cache_dir="cache"):
    if not os.path.exists(cache_dir):
        os.makedirs(cache_dir)
    
    lat_prefix = tile_name[0]
    lat_val = tile_name[1:3]
    
    url = f"https://s3.amazonaws.com/elevation-tiles-prod/skadi/{lat_prefix}{lat_val}/{tile_name}.hgt.gz"
    gz_path = os.path.join(cache_dir, f"{tile_name}.hgt.gz")
    hgt_path = os.path.join(cache_dir, f"{tile_name}.hgt")
    tif_path = os.path.join(cache_dir, f"{tile_name}.tif")
    
    if os.path.exists(tif_path):
        return tif_path

    try:
        print(f"Downloading {tile_name}...")
        urllib.request.urlretrieve(url, gz_path)
        
        with gzip.open(gz_path, 'rb') as f_in:
            with open(hgt_path, 'wb') as f_out:
                shutil.copyfileobj(f_in, f_out)
        
        with rasterio.open(hgt_path) as src:
            meta = src.meta.copy()
            meta.update(driver='GTiff')
            with rasterio.open(tif_path, 'w', **meta) as dest:
                dest.write(src.read())
        
        os.remove(gz_path)
        os.remove(hgt_path)
        return tif_path
    except Exception as e:
        print(f"Failed to download {tile_name}: {e}")
        return None

def fetch_bbox_dem(min_lat, min_lon, max_lat, max_lon, output_filename="merged_dem.tif"):
    lat_range = range(math.floor(min_lat), math.ceil(max_lat))
    lon_range = range(math.floor(min_lon), math.ceil(max_lon))
    
    tiles_to_fetch = []
    for lat in lat_range:
        for lon in lon_range:
            tiles_to_fetch.append(get_tile_name(lat, lon))
    
    tif_files = []
    for tile in tiles_to_fetch:
        path = download_tile(tile)
        if path:
            tif_files.append(path)
    
    if not tif_files:
        raise Exception("No tiles downloaded.")
    
    if len(tif_files) == 1:
        shutil.copy(tif_files[0], output_filename)
        return output_filename
    
    print(f"Merging {len(tif_files)} tiles...")
    src_files_to_mosaic = []
    for fp in tif_files:
        src = rasterio.open(fp)
        src_files_to_mosaic.append(src)
        
    mosaic, out_trans = merge(src_files_to_mosaic)
    out_meta = src_files_to_mosaic[0].meta.copy()
    out_meta.update({
        "driver": "GTiff",
        "height": mosaic.shape[1],
        "width": mosaic.shape[2],
        "transform": out_trans
    })
    
    with rasterio.open(output_filename, "w", **out_meta) as dest:
        dest.write(mosaic)
        
    for src in src_files_to_mosaic:
        src.close()
        
    return output_filename

if __name__ == "__main__":
    # Test with a small area
    fetch_bbox_dem(41.3, -122.3, 41.5, -122.1, "test_shasta.tif")
