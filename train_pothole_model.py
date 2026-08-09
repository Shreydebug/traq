import torch
from ultralytics import YOLO
from pathlib import Path

# Configuration
DATASET_CONFIG = "dataset/data.yaml"
MODEL_NAME = "yolov8n"  # Nano model for fast CPU training
EPOCHS = 30  # Training epochs
BATCH_SIZE = 8  # Reduced for CPU training
IMGSZ = 416  # Reduced resolution for faster training
DEVICE = 0 if torch.cuda.is_available() else "cpu"  # GPU if available, else CPU

# Output model path
OUTPUT_MODEL = "model/pothole_detector.pt"

print("=" * 60)
print("🚀 POTHOLE DETECTION MODEL TRAINING")
print("=" * 60)

# Check if dataset config exists
if not Path(DATASET_CONFIG).exists():
    print(f"❌ Error: {DATASET_CONFIG} not found!")
    exit()

print(f"📊 Dataset config: {DATASET_CONFIG}")
print(f"🎯 Model: YOLOv8{MODEL_NAME.split('8')[1]}")
print(f"⚙️  Training on: {'GPU (CUDA)' if isinstance(DEVICE, int) else 'CPU'}")
print(f"📈 Epochs: {EPOCHS}, Batch Size: {BATCH_SIZE}, Image Size: {IMGSZ}")
print("=" * 60)

# Load model
print("\n📦 Loading YOLOv8 model...")
model = YOLO(f"{MODEL_NAME}.pt")
model.to(DEVICE)

# Start training
print("\n🔄 Starting training...\n")
try:
    results = model.train(
        data=DATASET_CONFIG,
        epochs=EPOCHS,
        imgsz=IMGSZ,
        batch=BATCH_SIZE,
        device=DEVICE,
        patience=5,  # Early stopping patience
        save=True,
        project="model",
        name="pothole_detector",
        plots=False,  # Disable plotting for faster training
        verbose=True
    )
    
    print("\n✅ Training completed!")
    print(f"📊 Results saved in: runs/detect/pothole_detector")
    
    # Evaluate on validation set
    print("\n📋 Evaluating on validation set...")
    metrics = model.val()
    
    print(f"\n📈 Validation Results:")
    print(f"   mAP50: {metrics.box.map50:.4f}")
    print(f"   mAP50-95: {metrics.box.map:.4f}")
    
    # Save the model
    trained_model_path = "model/pothole_detector_trained.pt"
    model.save(trained_model_path)
    print(f"\n💾 Model saved to: {trained_model_path}")
    
    print("\n" + "=" * 60)
    print("✨ Training pipeline completed successfully!")
    print("=" * 60)
    
except KeyboardInterrupt:
    print("\n⚠️ Training interrupted by user")
except Exception as e:
    print(f"\n❌ Error during training: {str(e)}")
    exit(1)
