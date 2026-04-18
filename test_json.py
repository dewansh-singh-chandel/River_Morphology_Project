import os, json
from dem_processor import DEMProcessor
from morphometrics import MorphometricCalculator
processor = DEMProcessor("sample_dem.tif")
processed_dem = processor.process_dem()
fdir, acc = processor.calculate_flow(processed_dem)
stream_net, stream_order = processor.extract_drainage_network(acc_threshold=500)
cell_size = abs(processor.grid.affine.a)
calculator = MorphometricCalculator(fdir, acc, stream_order, cell_size)
metrics = calculator.calculate_metrics()

def sanitize_for_json(obj):
    if isinstance(obj, dict):
        return {k: sanitize_for_json(v) for k, v in obj.items()}
    elif hasattr(obj, 'item'):
        return obj.item()
    return obj

clean_metrics = sanitize_for_json(metrics)
print("SUCCESS:", json.dumps(clean_metrics)[:100])
