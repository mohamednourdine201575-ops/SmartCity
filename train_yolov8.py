"""
this is train file

A craftsman must sharpen his tools to do his job well.
Sharp tools make good work

"""
from ultralytics import YOLO
import torch
from pathlib import Path


def _select_device():
    if torch.cuda.is_available():
        return 0
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def train_model():
    # All paths are based on the directory where this file is located, works no matter which working directory you launch from
    current_dir = Path(__file__).parent.absolute()
    datasets_path = current_dir / "datasets"

    # Ultralytics may not resolve the `path` relative to the YAML file directory, so we generate a temporary YAML with absolute path
    yaml_path = current_dir / "data_tt100k.yaml"
    with open(yaml_path, "r", encoding="utf-8") as f:
        lines = f.readlines()

    temp_yaml = current_dir / "data_tt100k_temp.yaml"
    with open(temp_yaml, "w", encoding="utf-8") as f:
        for line in lines:
            if line.startswith("path"):
                f.write(f"path: {datasets_path}\n")
            else:
                f.write(line)

    try:
        # load best weights from the completed run to continue improving
        model = YOLO(str(current_dir / "runs" / "train" / "tt100k_yolov8" / "weights" / "best.pt"))
        model.train(
            # Dataset configuration file
            data=str(temp_yaml),
            # Additional training epochs
            epochs=30,
            # Opencv read images ==> Normalization of dimensions
            # Input images will be resized to 640×640
            imgsz=640,
            # Batch size. Reduce to 8 or 4 if out of VRAM
            batch=16,
            # Use CUDA GPU if available, Apple Silicon MPS on Mac, otherwise CPU
            device=_select_device(),
            # Number of data loading threads
            workers=4,
            # Root directory for training outputs
            project=str(current_dir / "runs" / "train"),
            # Subfolder name. Weights saved at runs/train/tt100k_yolov8/weights
            name="tt100k_yolov8",
            # If true, overwrite; false, do not retain
            exist_ok=False,
            # Early stop if mAP does not improve for 20 consecutive epochs
            patience=20,
            # Save model weights
            save=True,
            # Save checkpoint every 10 epochs
            save_period=10,
            # Generate confusion matrix, PR curve and other charts
            plots=True,
            # Evaluate on validation set after each epoch
            val=True,
            # Avoid caching all decoded images in RAM on systems with limited memory
            cache=False,
            # Optimizer type
            optimizer="SGD",
            # Initial learning rate (lower for fine-tuning from best.pt)
            lr0=0.003,
            # Final learning rate = lr0 × lrf
            lrf=0.01,
            # SGD momentum
            momentum=0.937,
            # Weight decay to reduce overfitting
            weight_decay=0.0005,
            # Warmup epochs
            warmup_epochs=3,
            # Disable horizontal flip: traffic signs (e.g. left/right turns) are orientation-sensitive
            fliplr=0.0,
            # Learning rate for bias terms during warmup
            warmup_bias_lr=0.1,
            # Momentum value during warmup
            warmup_momentum=0.8,
            # Loss weight for bounding box regression
            box=7.5,
            # Loss weight for classification
            cls=0.8,
            # Loss weight for Distribution Focal Loss (DFL)
            dfl=1.5,
            # Print training log for each epoch
            verbose=True,
        )

        best_weights = model.trainer.best
        print(f"\n train finished, BestModel:{best_weights},LastModel:{model.trainer.last}")

        # Re-evaluate on the validation set using the best weights
        best_model = YOLO(str(best_weights)) if best_weights and Path(best_weights).exists() else model
        metrics = best_model.val()
        print(f"mAP50:{metrics.box.map50:.4f}")
        print(f"mAP50~95:{metrics.box.map:.4f}")
        print(f"Precision:{metrics.box.mp:.4f}")
        print(f"Recall:{metrics.box.mr:.4f}")
    finally:
        if temp_yaml.exists():
            temp_yaml.unlink()
if __name__ == '__main__':
    train_model()
