"""Train custom YOLOv8 model on Indian number plate dataset.

This is a skeleton script for training a custom YOLO model on license plates.
You'll need to prepare a dataset in YOLO format.

Dataset structure:
    dataset/
        images/
            train/
            val/
        labels/
            train/
            val/
        data.yaml

data.yaml format:
    train: ../dataset/images/train
    val: ../dataset/images/val
    nc: 1  # number of classes
    names: ['license_plate']
"""
import argparse
import logging
from pathlib import Path
from ultralytics import YOLO

logging.basicConfig(
    level=logging.INFO,
    format='%(asctime)s - %(name)s - %(levelname)s - %(message)s'
)
logger = logging.getLogger(__name__)


def train_yolo_model(
    base_model: str = 'yolov8n.pt',
    data_yaml: str = 'dataset/data.yaml',
    epochs: int = 100,
    imgsz: int = 640,
    batch: int = 16,
    device: str = '0',
    project: str = 'runs/train',
    name: str = 'license_plate_detector'
):
    """
    Train YOLOv8 model on custom dataset.
    
    Args:
        base_model: Base model to start from (yolov8n.pt, yolov8s.pt, etc.)
        data_yaml: Path to data.yaml file
        epochs: Number of training epochs
        imgsz: Image size
        batch: Batch size
        device: Device to use ('0' for GPU, 'cpu' for CPU)
        project: Project directory
        name: Run name
    """
    logger.info(f"Training YOLOv8 model: {name}")
    logger.info(f"Base model: {base_model}")
    logger.info(f"Dataset: {data_yaml}")
    
    # Check if dataset exists
    data_path = Path(data_yaml)
    if not data_path.exists():
        logger.error(f"Dataset file not found: {data_yaml}")
        logger.error("Please prepare a dataset in YOLO format first.")
        return
    
    # Load base model
    model = YOLO(base_model)
    
    # Train
    try:
        results = model.train(
            data=data_yaml,
            epochs=epochs,
            imgsz=imgsz,
            batch=batch,
            device=device,
            project=project,
            name=name,
            patience=20,
            save=True,
            plots=True,
            val=True,
            cache=True,
            workers=8
        )
        
        logger.info("Training completed successfully!")
        logger.info(f"Results saved to: {project}/{name}")
        logger.info(f"Best model: {project}/{name}/weights/best.pt")
        
        # Validate
        metrics = model.val()
        logger.info(f"Validation metrics:")
        logger.info(f"  mAP50: {metrics.box.map50:.4f}")
        logger.info(f"  mAP50-95: {metrics.box.map:.4f}")
    
    except Exception as e:
        logger.error(f"Training failed: {e}")
        raise


def export_model(model_path: str, format: str = 'onnx'):
    """
    Export trained model to different formats.
    
    Args:
        model_path: Path to trained model (.pt file)
        format: Export format (onnx, torchscript, etc.)
    """
    logger.info(f"Exporting model {model_path} to {format}")
    
    model = YOLO(model_path)
    model.export(format=format)
    
    logger.info("Export completed!")


def main():
    """Main entry point."""
    parser = argparse.ArgumentParser(description='Train YOLOv8 for License Plate Detection')
    parser.add_argument('--mode', choices=['train', 'export'], default='train', help='Mode')
    parser.add_argument('--base-model', default='yolov8n.pt', help='Base model')
    parser.add_argument('--data', default='dataset/data.yaml', help='Dataset YAML file')
    parser.add_argument('--epochs', type=int, default=100, help='Training epochs')
    parser.add_argument('--imgsz', type=int, default=640, help='Image size')
    parser.add_argument('--batch', type=int, default=16, help='Batch size')
    parser.add_argument('--device', default='0', help='Device (0 for GPU, cpu for CPU)')
    parser.add_argument('--project', default='runs/train', help='Project directory')
    parser.add_argument('--name', default='license_plate_detector', help='Run name')
    parser.add_argument('--model-path', help='Model path for export')
    parser.add_argument('--export-format', default='onnx', help='Export format')
    
    args = parser.parse_args()
    
    if args.mode == 'train':
        train_yolo_model(
            base_model=args.base_model,
            data_yaml=args.data,
            epochs=args.epochs,
            imgsz=args.imgsz,
            batch=args.batch,
            device=args.device,
            project=args.project,
            name=args.name
        )
    elif args.mode == 'export':
        if not args.model_path:
            logger.error("--model-path is required for export mode")
            return
        export_model(args.model_path, args.export_format)


if __name__ == '__main__':
    main()
