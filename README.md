# Smart City ITS

A PyQt6 desktop app for detecting traffic signs in images, videos, and live camera feeds. It includes a local SQLite database for accounts and detection history, model controls, and training metrics.

## Features

- Sign in and register local accounts.
- Detect traffic signs in a still image, video, or camera stream.
- Review detections, confidence scores, and class counts.
- Browse and export detection history.
- Select model weights and adjust confidence, IoU, and detection limits.
- View training charts from a YOLO results CSV.

## Requirements

- Python 3.10 or newer
- A camera is optional and only needed for the live camera page.
- A trained model checkpoint is required to run detections. The default path is `runs/train/tt100k_yolov8/weights/best.pt`.

Install the Python dependencies and start the app from the project directory:

```bash
python -m pip install -r requirements.txt
python app.py
```

The app creates its SQLite database at `data/app.db` on first launch. It seeds an `admin` account with password `admin123`; change or remove that account before using the app with sensitive data.

## Model and training files

Detection is implemented in `utils/detector.py` using Ultralytics YOLO. The image, video, and camera pages use the model path selected on the Model page. The Metrics page reads `runs/train/tt100k_yolov8/results.csv`; if the file is absent, training charts are unavailable.

The current best saved run recorded validation mAP50 of **0.9593** and mAP50-95 of **0.7544** at epoch 80. These are validation results; no held-out test evaluation is included.

The prepared dataset, model checkpoints, training outputs, local SQLite database, screenshots, and course report files are excluded from this repository. To run inference, provide a compatible checkpoint at the default path or select one in the Model page. To train, prepare the dataset under `datasets/` as described by `data_tt100k.yaml`.

To train or fine-tune a model, review `data_tt100k.yaml` and the scripts `train_yolov8.py` and `train_yolov8_next.py`. Training requires the dataset under `datasets/` and a compatible starting checkpoint. Training can use significant disk space and compute resources.

## Project layout

```text
app.py                 Application entry point
login_window.py        Sign-in and registration
main_window.py         Navigation and shared application state
pages/                 Image, video, camera, history, model, and metrics views
utils/database.py      SQLite accounts and detection history
utils/detector.py      YOLO model loading, inference, and worker threads
utils/helpers.py       Shared Qt and image helpers
utils/styles.py        Application styles
assets/                App icons and their source generators
data_tt100k.yaml       Dataset configuration
train_yolov8*.py       Training scripts
```

## Notes

- Detection history is shared across accounts.
- The camera page tries camera indices 0 through 10; it does not enumerate devices.
- The model information panel lists the 45 TT100K class names. Update it if you use a model trained with different classes.
