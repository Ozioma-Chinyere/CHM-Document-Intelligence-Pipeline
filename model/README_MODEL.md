
# Model Weights

The YOLOv8 model weight file (`best.pt`) is **not included** in this public repository because it was trained on confidential, proprietary data.

## Using Your Own Model

To run this pipeline, you must provide your own YOLOv8 weights:

1. Train a model using the official Ultralytics YOLOv8 training guide:  
   https://docs.ultralytics.com/modes/train/
2. Rename your trained weights file to `best.pt`.
3. Place `best.pt` inside this `/model/` directory.

## Graceful Degradation

If no custom model is provided:

- The pipeline automatically attempts to download and use the public `yolov8n.pt` model (generic YOLOv8 nano weights).
- If no model can be loaded, the pipeline **skips logo detection** while continuing all other processing steps normally.

This ensures the pipeline remains functional even without a trained model.