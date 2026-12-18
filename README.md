# Smart City ITS

**A desktop computer vision prototype for traffic sign detection.** Smart City ITS combines a YOLOv8 model with a PyQt6 application for analyzing images, videos, and camera streams.

![Smart City ITS model validation dashboard](assets/model-performance-dashboard.png)

<p align="center"><sub>Best recorded validation results for the YOLOv8s baseline. Validation metrics are not test-set results.</sub></p>

## Project overview

The application provides a graphical workflow for running traffic sign detection, reviewing confidence scores, adjusting inference settings, and browsing local detection history. Training utilities and a dataset configuration are included for model development.

### Highlights

- Detect signs in still images, video files, and camera streams.
- Display labeled bounding boxes and confidence scores.
- Configure confidence, IoU, and maximum detections.
- Save and review local detection history.
- View training curves and summary metrics when a YOLO results CSV is available.
- Train or fine-tune YOLO models with the included scripts.

## Model validation results

The strongest saved run is a 45-class YOLOv8s model. Its best recorded validation checkpoint was selected at epoch 80 of a 100-epoch run.

| Metric | Validation result |
| --- | ---: |
| Precision | 94.1% |
| Recall | 90.3% |
| mAP@50 | 95.9% |
| mAP@50–95 | 75.4% |

The prepared dataset contains 9,738 images across its training, validation, and test splits. **No held-out test evaluation or reproducible deployment latency benchmark is currently recorded.**

## Technology

- Python
- Ultralytics YOLOv8 and PyTorch
- OpenCV
- PyQt6
- SQLite
- Matplotlib

## Getting started

Use Python 3.10 or newer. From the project directory, create an environment, install dependencies, and launch the application.

### macOS and Linux

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
python app.py
```

### Windows PowerShell

```powershell
py -3 -m venv .venv
.venv\Scripts\Activate.ps1
python -m pip install -r requirements.txt
python app.py
```

The application initializes its local SQLite database on first launch.

## Model weights and dataset

Large files are intentionally not stored in this repository. The prepared dataset, model checkpoints, training outputs, and local database are excluded.

For inference, provide a compatible YOLO checkpoint. The default model path is:

```text
runs/train/tt100k_yolov8/weights/best.pt
```

Alternatively, choose a checkpoint in the Model page. To train, prepare the dataset under `datasets/` in the folder structure specified by `data_tt100k.yaml`, then use `train_yolov8.py` or `train_yolov8_next.py`. Training can require substantial compute and storage.

The Metrics page reads `runs/train/tt100k_yolov8/results.csv`. Add the corresponding YOLO results file to enable the in-app training charts.

## Demo account and security

On a fresh local database, the app seeds the demo account **admin / admin123**. This project is a local prototype: its current password storage uses unsalted MD5 and is not suitable for sensitive data or production deployment. Change or remove the seeded account and replace the password storage before using it beyond a controlled demo.

## Project structure

```text
app.py                  Application entry point
login_window.py         Sign-in and registration UI
main_window.py          Main window and page navigation
pages/                  Image, video, camera, history, model, and metrics pages
utils/detector.py       YOLO loading, inference, and background workers
utils/database.py       SQLite account and detection-history operations
assets/                 Application icons and model dashboard image
data_tt100k.yaml        45-class dataset configuration
train_yolov8*.py        Training and fine-tuning scripts
train_kaggle.ipynb      Kaggle/local training notebook
```
