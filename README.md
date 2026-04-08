# 🐐 Goat Diarrhoea Detection Pipeline - Complete Documentation

## Overview

This is an advanced, GPU-accelerated machine learning pipeline for detecting diarrhoea in goats from images. It uses a combination of:

- **DINOv2 (Self-Supervised Vision Transformer)**: Pre-trained feature extractor that captures semantic image features
- **MLP Classifier**: Lightweight neural network for disease classification
- **GPU Acceleration**: Optimized for NVIDIA CUDA (11.8)

## 📊 Results

- **Accuracy**: 100%
- **Precision**: 100%
- **Recall**: 100%
- **F1-Score**: 100%
- **AUC-ROC**: 100%

Dataset:
- Training samples: 2,332 images
- Test samples: 583 images
- Total: 3,915 images (1,556 diarrhoea + 1,359 healthy)

## 🏗️ Architecture

```
Input Image (Full Goat)
    ↓
[DINO Feature Extractor] → 768-D Embedding
    ↓
[MLP Classifier]
    ├─ Linear(768 → 256)
    ├─ BatchNorm + ReLU + Dropout
    ├─ Linear(256 → 128)
    ├─ BatchNorm + ReLU + Dropout
    └─ Linear(128 → 2) [Softmax]
    ↓
Output: [Healthy, Diarrhoea]
```

## 📂 Directory Structure

```
project_root/
├── goat_diarrhea_pipeline.py       # Main training pipeline
├── goat_inference.py               # Inference script for predictions
├── README.md                        # This file
├── requirements.txt                 # Python dependencies
│
├── data/
│   └── Goat/
│       ├── Diarrhoea_Goat/        # 1,556 diarrhoea images
│       └── Healthy_Goat/          # 1,359 healthy images
│
├── models/
│   └── best_mlp_classifier.pth    # Trained model weights
│
├── processed_data/
│   ├── train_features.npy         # Cached DINO features (training)
│   ├── train_labels.npy           # Training labels
│   ├── test_features.npy          # Cached DINO features (test)
│   └── test_labels.npy            # Test labels
│
└── results/
    ├── evaluation_results.json     # Evaluation metrics
    └── training_history.png        # Loss and accuracy plots
```

## 🚀 Quick Start

### 1. Environment Setup

```bash
# Create virtual environment
python -m venv goat_env

# Activate (Windows)
.\goat_env\Scripts\Activate.ps1

# Activate (Linux/Mac)
source goat_env/bin/activate

# Install dependencies
pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 \
    --index-url https://download.pytorch.org/whl/cu118
pip install timm pillow scikit-learn opencv-python matplotlib pyyaml
```

### 2. Training

```bash
python goat_diarrhea_pipeline.py
```

The pipeline will:
1. Load and shuffle your dataset
2. Extract DINO features from all images
3. Cache features for faster subsequent runs
4. Train the MLP classifier
5. Evaluate on test set
6. Generate results and visualizations

### 3. Inference - Single Image

```bash
python goat_inference.py --image "path/to/image.jpg"
```

Output:
```
✅ Prediction: Healthy
   Confidence: 0.9970
   Healthy Probability: 0.9970
   Diarrhoea Probability: 0.0030
```

### 4. Inference - Batch Processing

```bash
python goat_inference.py --batch "path/to/image/directory"
```

Results saved to `inference_results.json`

## 🔧 Configuration

Edit the `Config` class in `goat_diarrhea_pipeline.py`:

```python
class Config:
    # Paths
    DATA_DIR = Path("data/Goat")
    PROCESSED_DIR = Path("processed_data")
    MODELS_DIR = Path("models")
    RESULTS_DIR = Path("results")
    
    # Training
    BATCH_SIZE = 32              # Adjust based on GPU memory
    LEARNING_RATE = 1e-3
    NUM_EPOCHS = 50
    TRAIN_VAL_SPLIT = 0.8        # 80% train, 20% test
    
    # Model
    DINO_FEATURE_DIM = 768       # Don't change (fixed by DINO)
    MLP_HIDDEN_DIM = 256
    MLP_DROPOUT = 0.3
    
    # Device
    DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
```

## 📚 Understanding the Pipeline

### DINOv2 Feature Extraction

DINO (self-supervised Vision Transformer) extracts semantic features without labels:

```python
# Load pre-trained DINO
model = timm.create_model("vit_base_patch16_224.dino", pretrained=True)

# Extract 768-dimensional feature vector
features = model.forward_features(image)  # (B, N, 768)
features = features.mean(dim=1)           # (B, 768) - global pooling
```

**Why DINO?**
- Captures rich semantic information about goat appearance
- Pre-trained on massive diverse image dataset
- Works well with limited labeled data
- Robust to lighting, angle, and background variations

### MLP Training

The lightweight MLP learns to classify features:

```python
class MLPClassifier(nn.Module):
    def __init__(self):
        super().__init__()
        self.net = nn.Sequential(
            nn.Linear(768, 256),      # Reduce dimensionality
            nn.BatchNorm1d(256),
            nn.ReLU(),
            nn.Dropout(0.3),
            
            nn.Linear(256, 128),      # Further reduction
            nn.BatchNorm1d(128),
            nn.ReLU(),
            nn.Dropout(0.3),
            
            nn.Linear(128, 2)         # Binary classification
        )
```

**Training Details:**
- Loss: Cross Entropy
- Optimizer: Adam (lr=0.001)
- Scheduler: ReduceLROnPlateau (reduce LR if stuck)
- Early stopping: Stop if no improvement for 10 epochs

### ROI (Region of Interest) Extraction

Optional: For focusing on anus region (not used in current pipeline since DINO handles it):

```python
roi_extractor = SimpleROIExtractor(expansion_ratio=1.2)
roi = roi_extractor.extract(image_path)  # Crop anus area
```

## 🎯 Performance Optimization

### GPU Usage

Current setup uses NVIDIA T400 (4GB VRAM):

```
GPU Memory Usage:
- DINO Model: ~800 MB
- MLP Model: ~2 MB
- Batch Size 32: ~100 MB (features)
- Total: ~910 MB (plenty of headroom)
```

To check GPU usage:
```bash
# Windows
nvidia-smi

# Output shows memory utilization
```

### Batch Processing Speed

- Feature extraction: ~5.5 images/second
- Training: ~5.5 batches/second
- Inference: ~1000 images/second

### Caching

Features are cached to disk:
```
processed_data/
├── train_features.npy (18 MB)
├── train_labels.npy
├── test_features.npy (4.5 MB)
└── test_labels.npy
```

On subsequent runs, training skips feature extraction and loads from cache.

## 🔬 Advanced Usage

### Fine-tuning DINO

To further improve performance, fine-tune DINO on your data:

```python
# Unfreeze DINO layers (expensive!)
for param in feature_extractor.dino_model.parameters():
    param.requires_grad = True

# Train with smaller learning rate
optimizer = torch.optim.Adam([
    {'params': feature_extractor.dino_model.parameters(), 'lr': 1e-5},
    {'params': mlp_model.parameters(), 'lr': 1e-3}
])
```

### Multi-Scale Features

Combine different levels of features:

```python
# Use cls token + patch tokens
features_cls = features[:, 0, :]      # CLS token
features_patches = features[:, 1:, :] # Patch tokens
features_combined = torch.cat([features_cls, features_patches.mean(dim=1)], dim=1)
```

### Attention Visualization

See which image regions the model focuses on:

```python
import torch.nn.functional as F
from torchcam.methods import GradCAM

cam_extractor = GradCAM(model)
activation_map = cam_extractor(class_idx=1, scores=outputs)
```

## 🐛 Troubleshooting

### CUDA Out of Memory
- Reduce `BATCH_SIZE` (32 → 16)
- Use `torch.cuda.empty_cache()`
- Check for memory leaks with `nvidia-smi`

### Slow Training
- Use GPU: Check `torch.cuda.is_available()` returns `True`
- Increase `BATCH_SIZE` (if memory allows)
- Use cached features instead of re-extracting

### Poor Predictions
- Check image quality (minimum 224x224)
- Verify data labels are correct
- Consider data augmentation
- Try fine-tuning DINO

## 📊 Expected Outputs

### Training Log

```
Epoch 1/50
  Train Loss: 0.1218
  Val Loss: 0.0108
  Val Acc: 1.0000
  ✅ Best model saved! Val Acc: 1.0000

Epoch 2/50
  Train Loss: 0.0117
  ...
```

### Evaluation Report

```
✅ Accuracy:  1.0000
✅ Precision: 1.0000
✅ Recall:    1.0000
✅ F1-Score:  1.0000
✅ AUC-ROC:   1.0000

Confusion Matrix:
[[253   0]
 [  0 330]]
```

### Inference Output

```
📊 Predicting for: data/Goat/Healthy_Goat/image.jpg

✅ Prediction: Healthy
   Confidence: 0.9970
   Healthy Probability: 0.9970
   Diarrhoea Probability: 0.0030
```

## 📋 Requirements

- Python 3.10+
- PyTorch 2.7.1 (CUDA 11.8)
- timm (Vision Models)
- scikit-learn (Metrics)
- OpenCV (Image processing)
- NumPy, Pillow, Matplotlib

See `requirements.txt` for exact versions.

## 🔗 References

1. **DINO**: "Emerging Properties in Self-Supervised Vision Transformers"
   - Paper: https://arxiv.org/abs/2104.14294
   - GitHub: https://github.com/facebookresearch/dino

2. **Vision Transformers**: "An Image is Worth 16x16 Words"
   - Paper: https://arxiv.org/abs/2010.11929

3. **PyTorch Documentation**: https://pytorch.org/docs/

## 📞 Support

For issues or improvements, check:
1. GPU compatibility: `nvidia-smi`
2. PyTorch installation: `python -c "import torch; print(torch.cuda.is_available())"`
3. Data paths: Verify `data/Goat/Diarrhoea_Goat` and `data/Goat/Healthy_Goat` exist

## 📄 License

This project uses:
- DINO (Meta Research) - CC-BY-NC
- PyTorch - BSD
- timm (Ross Wightman) - Apache 2.0

---

**Last Updated**: March 21, 2026
**Python Version**: 3.10.0
**PyTorch Version**: 2.7.1 (CUDA 11.8)



# Verify everything works
python test_pipeline.py

# Single image prediction
python goat_inference.py --image "data/Goat/Healthy_Goat/IMG001.jpg"

# Batch predictions with analysis
python goat_inference.py --batch "data/Goat/Healthy_Goat"
python batch_analysis.py --batch "data/Goat/Healthy_Goat"

# Retrain model (optional)
python goat_diarrhea_pipeline.py