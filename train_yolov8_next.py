"""Fine-tune the best saved TT100K model in a separate run directory.

Run from any directory with: python train_yolov8_next.py
The original checkpoint and its run outputs are left untouched.
"""

from pathlib import Path

import torch
from ultralytics import YOLO


ROOT = Path(__file__).resolve().parent
DATASET_ROOT = ROOT / "datasets"
DATA_YAML = ROOT / "data_tt100k.yaml"
START_WEIGHTS = ROOT / "runs" / "train" / "tt100k_yolov8" / "weights" / "best.pt"
PROJECT = ROOT / "runs" / "train"
RUN_NAME = "tt100k_yolov8_next"


def select_device():
    if torch.cuda.is_available():
        return 0
    if torch.backends.mps.is_available():
        return "mps"
    return "cpu"


def make_absolute_data_yaml() -> Path:
    """Write a temporary dataset YAML with a path rooted at this project."""
    if not DATA_YAML.is_file():
        raise FileNotFoundError(f"Dataset config not found: {DATA_YAML}")
    if not DATASET_ROOT.is_dir():
        raise FileNotFoundError(f"Dataset directory not found: {DATASET_ROOT}")

    output = ROOT / "data_tt100k_next_temp.yaml"
    lines = DATA_YAML.read_text(encoding="utf-8").splitlines()
    replaced = False
    with output.open("w", encoding="utf-8") as stream:
        for line in lines:
            if line.lstrip().startswith("path:"):
                indent = line[: len(line) - len(line.lstrip())]
                stream.write(f'{indent}path: "{DATASET_ROOT.as_posix()}"\n')
                replaced = True
            else:
                stream.write(line + "\n")
    if not replaced:
        output.unlink(missing_ok=True)
        raise ValueError(f"No 'path:' entry found in {DATA_YAML}")
    return output


def print_metrics(label, metrics):
    print(
        f"{label}: mAP50={metrics.box.map50:.4f} "
        f"mAP50-95={metrics.box.map:.4f} "
        f"precision={metrics.box.mp:.4f} recall={metrics.box.mr:.4f}"
    )


def main():
    if not START_WEIGHTS.is_file():
        raise FileNotFoundError(
            f"Starting checkpoint not found: {START_WEIGHTS}\n"
            "Use the run with the best validation metrics as START_WEIGHTS."
        )

    data_path = make_absolute_data_yaml()
    try:
        print(f"Starting checkpoint: {START_WEIGHTS}")
        print(f"Dataset config: {data_path}")
        print(f"Device: {select_device()}")

        # Record a fresh baseline on the same validation set before training.
        baseline_model = YOLO(str(START_WEIGHTS))
        baseline_metrics = baseline_model.val(
            data=str(data_path), imgsz=640, batch=16, device=select_device(),
            split="val", plots=False,
        )
        print_metrics("Before fine-tuning", baseline_metrics)

        model = YOLO(str(START_WEIGHTS))
        model.train(
            data=str(data_path),
            epochs=30,
            imgsz=640,
            batch=16,
            device=select_device(),
            workers=4,
            project=str(PROJECT),
            name=RUN_NAME,
            exist_ok=False,
            patience=10,
            save=True,
            save_period=10,
            plots=True,
            val=True,
            cache=False,
            optimizer="SGD",
            lr0=0.001,
            lrf=0.01,
            momentum=0.937,
            weight_decay=0.0005,
            warmup_epochs=3,
            # Match the original run's horizontal-flip setting.
            fliplr=0.5,
            seed=0,
            deterministic=True,
            verbose=True,
        )

        best_weights = Path(model.trainer.best)
        if not best_weights.is_file():
            raise FileNotFoundError(f"Training did not produce best weights: {best_weights}")

        # Evaluate the saved best checkpoint on the exact same validation split.
        final_model = YOLO(str(best_weights))
        final_metrics = final_model.val(
            data=str(data_path), imgsz=640, batch=16, device=select_device(),
            split="val", plots=False,
        )
        print_metrics("After fine-tuning", final_metrics)
        print(f"Best checkpoint: {best_weights}")
        print("Keep the existing app model unless the new checkpoint validates better.")
    finally:
        data_path.unlink(missing_ok=True)


if __name__ == "__main__":
    main()
