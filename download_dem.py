import urllib.request
import os

def download_sample_dem():
    # URL to a conditioned sample DEM from the pysheds github repository
    url = "https://raw.githubusercontent.com/mdbartos/pysheds/master/data/dem.tif"
    output_filename = "sample_dem.tif"
    
    if os.path.exists(output_filename):
        print(f"{output_filename} already exists. Skipping download.")
        return
        
    print(f"Downloading sample DEM from {url}...")
    try:
        urllib.request.urlretrieve(url, output_filename)
        print(f"Successfully downloaded {output_filename}")
    except Exception as e:
        print(f"Error downloading DEM: {e}")
        print("Please download a DEM manually and save it as 'sample_dem.tif'")

if __name__ == "__main__":
    download_sample_dem()
