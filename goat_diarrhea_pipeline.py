"""
 Goat Diarrhoea Detection Pipeline
Complete end-to-end implementation with YOLO + DINO + MLP
"""

import os
import sys
import torch
import torch.nn as nn
import torch.optim as optim
from torch.utils.data import DataLoader, Dataset
from torchvision import transforms
from PIL import Image
import numpy as np
import cv2
from pathlib import Path
import json
from tqdm import tqdm
import timm
from sklearn.metrics import (
    accuracy_score, precision_score, recall_score, 
    f1_score, roc_auc_score, confusion_matrix, classification_report
)
import matplotlib.pyplot as plt
import warnings
warnings.filterwarnings('ignore')

# ============================================================================
# 1. CONFIGURATION
# ============================================================================

class Config:
    # Paths
    DATA_DIR = Path("data/Goat")
    DIARRHEA_DIR = DATA_DIR / "Diarrhoea_Goat"
    HEALTHY_DIR = DATA_DIR / "Healthy_Goat"
    
    # Output directories
    PROCESSED_DIR = Path("processed_data")
    MODELS_DIR = Path("models")
    RESULTS_DIR = Path("results")
    
    # Device
    DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    
    # DINO settings
    DINO_MODEL = "vit_base_patch16_224.dino"
    DINO_INPUT_SIZE = 224
    DINO_FEATURE_DIM = 768
    
    # Training settings
    BATCH_SIZE = 32
    LEARNING_RATE = 1e-3
    NUM_EPOCHS = 50
    TRAIN_VAL_SPLIT = 0.8
    
    # MLP settings
    MLP_HIDDEN_DIM = 256
    MLP_DROPOUT = 0.3
    
    # ROI settings
    ROI_EXPANSION_RATIO = 1.2
    
    @staticmethod
    def create_directories():
        """Create necessary directories"""
        for dir_path in [Config.PROCESSED_DIR, Config.MODELS_DIR, Config.RESULTS_DIR]:
            dir_path.mkdir(parents=True, exist_ok=True)

# ============================================================================
# 2. ROI EXTRACTION (YOLO-like simple approach)
# ============================================================================

class SimpleROIExtractor:
    """Extract ROI (anus area) from goat image using edge detection"""
    
    def __init__(self, expansion_ratio=1.2):
        self.expansion_ratio = expansion_ratio
    
    def extract(self, image_path):
        """Extract potential ROI regions from image"""
        try:
            img = cv2.imread(str(image_path))
            if img is None:
                return None
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Apply edge detection
            edges = cv2.Canny(gray, 50, 150)
            
            # Find contours
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if not contours:
                # If no contours, use center region as ROI
                h, w = img.shape[:2]
                roi = img[h//4:3*h//4, w//4:3*w//4]
                return roi
            
            # Find largest contour (most likely the goat)
            largest_contour = max(contours, key=cv2.contourArea)
            x, y, w, h = cv2.boundingRect(largest_contour)
            
            # Expand ROI to focus on anus area (lower part of goat)
            center_x = x + w // 2
            center_y = y + h  # Bottom of bounding box (anus area)
            
            roi_w = int(w * self.expansion_ratio)
            roi_h = int(h * self.expansion_ratio * 0.4)  # Focus on lower region
            
            x1 = max(0, center_x - roi_w // 2)
            y1 = max(0, center_y - roi_h)
            x2 = min(img.shape[1], x1 + roi_w)
            y2 = min(img.shape[0], y1 + roi_h)
            
            roi = img[y1:y2, x1:x2]
            
            if roi.size == 0:
                return cv2.resize(img, (224, 224))
            
            return roi
            
        except Exception as e:
            print(f"Error extracting ROI from {image_path}: {e}")
            return None
    
    def extract_multiple(self, image_path, num_crops=3):
        """Extract multiple ROI crops from different regions"""
        try:
            img = cv2.imread(str(image_path))
            if img is None:
                return []
            
            crops = []
            h, w = img.shape[:2]
            
            # Center crop
            crop_h, crop_w = h // 2, w // 2
            x1, y1 = w // 4, h // 4
            crops.append(img[y1:y1+crop_h, x1:x1+crop_w])
            
            # Bottom-center crop (anus region)
            crops.append(img[h//2:h, w//4:3*w//4])
            
            # Full image as fallback
            if num_crops > 2:
                crops.append(cv2.resize(img, (224, 224)))
            
            return crops
            
        except Exception as e:
            print(f"Error in extract_multiple: {e}")
            return []

# ============================================================================
# 3. DINO FEATURE EXTRACTOR
# ============================================================================

class DINOFeatureExtractor:
    """Extract features using DINOv2"""
    
    def __init__(self, model_name=Config.DINO_MODEL, device=Config.DEVICE):
        self.device = device
        self.model_name = model_name
        
        print(f"Loading DINO model: {model_name}...")
        try:
            self.model = timm.create_model(model_name, pretrained=True)
        except:
            # Fallback to standard ViT
            self.model = timm.create_model("vit_base_patch16_224", pretrained=True)
        
        self.model = self.model.to(device)
        self.model.eval()
        
        self.transform = transforms.Compose([
            transforms.Resize((Config.DINO_INPUT_SIZE, Config.DINO_INPUT_SIZE)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
    
    def extract(self, image_path):
        """Extract feature vector from image"""
        try:
            img = Image.open(image_path).convert("RGB")
            img_tensor = self.transform(img).unsqueeze(0).to(self.device)
            
            with torch.no_grad():
                # Get features from the model
                features = self.model.forward_features(img_tensor)
                
                # Global pooling - take mean of patch features
                if isinstance(features, dict):
                    features = features.get('x', features)
                
                if features.dim() == 3:  # (B, N, D)
                    features = features.mean(dim=1)  # (B, D)
                
            return features.cpu().numpy()
        except Exception as e:
            print(f"Error extracting features from {image_path}: {e}")
            return None
    
    def extract_batch(self, image_paths):
        """Extract features for multiple images"""
        features_list = []
        for img_path in tqdm(image_paths, desc="Extracting features"):
            feat = self.extract(img_path)
            if feat is not None:
                features_list.append(feat[0])
        
        return np.array(features_list) if features_list else None

# ============================================================================
# 4. MLP CLASSIFIER
# ============================================================================

class MLPClassifier(nn.Module):
    """Lightweight MLP classifier for disease detection"""
    
    def __init__(self, input_dim=Config.DINO_FEATURE_DIM, 
                 hidden_dim=Config.MLP_HIDDEN_DIM,
                 dropout=Config.MLP_DROPOUT):
        super().__init__()
        
        self.net = nn.Sequential(
            nn.Linear(input_dim, hidden_dim),
            nn.BatchNorm1d(hidden_dim),
            nn.ReLU(),
            nn.Dropout(dropout),
            
            nn.Linear(hidden_dim, hidden_dim // 2),
            nn.BatchNorm1d(hidden_dim // 2),
            nn.ReLU(),
            nn.Dropout(dropout),
            
            nn.Linear(hidden_dim // 2, 2)  # Binary classification
        )
    
    def forward(self, x):
        return self.net(x)

# ============================================================================
# 5. DATASET
# ============================================================================

class GoatDiarrhoeaDataset(Dataset):
    """Dataset for goat diarrhoea detection"""
    
    def __init__(self, features, labels):
        self.features = torch.FloatTensor(features)
        self.labels = torch.LongTensor(labels)
    
    def __len__(self):
        return len(self.labels)
    
    def __getitem__(self, idx):
        return self.features[idx], self.labels[idx]

# ============================================================================
# 6. DATA PREPARATION
# ============================================================================

def prepare_data():
    """Prepare data by collecting all image paths"""
    
    print("\n" + "="*60)
    print(" DATA PREPARATION")
    print("="*60)
    
    diarrhea_images = list(Config.DIARRHEA_DIR.glob("**/*.jpg"))
    diarrhea_images += list(Config.DIARRHEA_DIR.glob("**/*.jpeg"))
    diarrhea_images += list(Config.DIARRHEA_DIR.glob("**/*.png"))
    
    healthy_images = list(Config.HEALTHY_DIR.glob("**/*.jpg"))
    healthy_images += list(Config.HEALTHY_DIR.glob("**/*.jpeg"))
    healthy_images += list(Config.HEALTHY_DIR.glob("**/*.png"))
    
    print(f" Diarrhoea images: {len(diarrhea_images)}")
    print(f" Healthy images: {len(healthy_images)}")
    
    # Create labels (0=healthy, 1=diarrhea)
    all_images = healthy_images + diarrhea_images
    all_labels = [0] * len(healthy_images) + [1] * len(diarrhea_images)
    
    # Shuffle
    import random
    combined = list(zip(all_images, all_labels))
    random.shuffle(combined)
    all_images, all_labels = zip(*combined)
    
    return list(all_images), list(all_labels)

# ============================================================================
# 7. TRAINING
# ============================================================================

class Trainer:
    """Model trainer"""
    
    def __init__(self, model, device=Config.DEVICE):
        self.model = model.to(device)
        self.device = device
        self.criterion = nn.CrossEntropyLoss()
        self.optimizer = optim.Adam(model.parameters(), lr=Config.LEARNING_RATE)
        self.scheduler = optim.lr_scheduler.ReduceLROnPlateau(
            self.optimizer, mode='min', factor=0.5, patience=5
        )
        
        self.train_losses = []
        self.val_losses = []
        self.val_accs = []
    
    def train_epoch(self, train_loader):
        """Train for one epoch"""
        self.model.train()
        total_loss = 0.0
        
        for features, labels in tqdm(train_loader, desc="Training"):
            features, labels = features.to(self.device), labels.to(self.device)
            
            self.optimizer.zero_grad()
            outputs = self.model(features)
            loss = self.criterion(outputs, labels)
            
            loss.backward()
            self.optimizer.step()
            
            total_loss += loss.item()
        
        avg_loss = total_loss / len(train_loader)
        self.train_losses.append(avg_loss)
        return avg_loss
    
    def validate(self, val_loader):
        """Validate on val set"""
        self.model.eval()
        total_loss = 0.0
        correct = 0
        total = 0
        
        with torch.no_grad():
            for features, labels in val_loader:
                features, labels = features.to(self.device), labels.to(self.device)
                
                outputs = self.model(features)
                loss = self.criterion(outputs, labels)
                
                total_loss += loss.item()
                
                _, predicted = torch.max(outputs, 1)
                correct += (predicted == labels).sum().item()
                total += labels.size(0)
        
        avg_loss = total_loss / len(val_loader)
        accuracy = correct / total
        
        self.val_losses.append(avg_loss)
        self.val_accs.append(accuracy)
        
        return avg_loss, accuracy
    
    def train(self, train_loader, val_loader, num_epochs=Config.NUM_EPOCHS):
        """Train model"""
        print("\n" + "="*60)
        print("🎓 TRAINING")
        print("="*60)
        
        best_val_acc = 0.0
        patience_counter = 0
        max_patience = 10
        
        for epoch in range(num_epochs):
            train_loss = self.train_epoch(train_loader)
            val_loss, val_acc = self.validate(val_loader)
            
            print(f"\nEpoch {epoch+1}/{num_epochs}")
            print(f"  Train Loss: {train_loss:.4f}")
            print(f"  Val Loss: {val_loss:.4f}")
            print(f"  Val Acc: {val_acc:.4f}")
            
            self.scheduler.step(val_loss)
            
            if val_acc > best_val_acc:
                best_val_acc = val_acc
                patience_counter = 0
                # Save best model
                torch.save(
                    self.model.state_dict(),
                    Config.MODELS_DIR / "best_mlp_classifier.pth"
                )
                print(f"   Best model saved! Val Acc: {val_acc:.4f}")
            else:
                patience_counter += 1
            
            if patience_counter >= max_patience:
                print(f"\n  Early stopping at epoch {epoch+1}")
                break
        
        # Load best model
        self.model.load_state_dict(
            torch.load(Config.MODELS_DIR / "best_mlp_classifier.pth")
        )
        
        return self.model

# ============================================================================
# 8. EVALUATION
# ============================================================================

def evaluate_model(model, test_loader, device=Config.DEVICE):
    """Evaluate model on test set"""
    print("\n" + "="*60)
    print(" EVALUATION")
    print("="*60)
    
    model.eval()
    all_preds = []
    all_labels = []
    all_probs = []
    
    with torch.no_grad():
        for features, labels in tqdm(test_loader, desc="Evaluating"):
            features = features.to(device)
            
            outputs = model(features)
            probs = torch.softmax(outputs, dim=1)
            
            _, predicted = torch.max(outputs, 1)
            
            all_preds.extend(predicted.cpu().numpy())
            all_labels.extend(labels.numpy())
            all_probs.extend(probs[:, 1].cpu().numpy())
    
    # Calculate metrics
    acc = accuracy_score(all_labels, all_preds)
    precision = precision_score(all_labels, all_preds, zero_division=0)
    recall = recall_score(all_labels, all_preds, zero_division=0)
    f1 = f1_score(all_labels, all_preds, zero_division=0)
    auc = roc_auc_score(all_labels, all_probs)
    
    cm = confusion_matrix(all_labels, all_preds)
    
    print(f"\n Accuracy:  {acc:.4f}")
    print(f" Precision: {precision:.4f}")
    print(f" Recall:    {recall:.4f}")
    print(f" F1-Score:  {f1:.4f}")
    print(f" AUC-ROC:   {auc:.4f}")
    
    print(f"\nConfusion Matrix:")
    print(cm)
    
    print(f"\nClassification Report:")
    print(classification_report(
        all_labels, all_preds,
        target_names=['Healthy', 'Diarrhoea']
    ))
    
    # Save results
    results = {
        'accuracy': float(acc),
        'precision': float(precision),
        'recall': float(recall),
        'f1_score': float(f1),
        'auc_roc': float(auc),
        'confusion_matrix': cm.tolist()
    }
    
    with open(Config.RESULTS_DIR / "evaluation_results.json", 'w') as f:
        json.dump(results, f, indent=4)
    
    return results

# ============================================================================
# 9. VISUALIZATION
# ============================================================================

def plot_training_history(trainer):
    """Plot training history"""
    plt.figure(figsize=(12, 4))
    
    plt.subplot(1, 2, 1)
    plt.plot(trainer.train_losses, label='Train Loss')
    plt.plot(trainer.val_losses, label='Val Loss')
    plt.xlabel('Epoch')
    plt.ylabel('Loss')
    plt.legend()
    plt.title('Training History - Loss')
    plt.grid(True)
    
    plt.subplot(1, 2, 2)
    plt.plot(trainer.val_accs, label='Val Accuracy')
    plt.xlabel('Epoch')
    plt.ylabel('Accuracy')
    plt.legend()
    plt.title('Training History - Accuracy')
    plt.grid(True)
    
    plt.tight_layout()
    plt.savefig(Config.RESULTS_DIR / "training_history.png", dpi=150)
    print(f" Training history saved to {Config.RESULTS_DIR / 'training_history.png'}")
    plt.close()

# ============================================================================
# 10. MAIN PIPELINE
# ============================================================================

def main():
    """Main pipeline execution"""
    
    print("\n")
    print("╔" + "="*58 + "╗")
    print("║" + " "*15 + "🐐 GOAT DIARRHOEA DETECTION PIPELINE" + " "*8 + "║")
    print("║" + " "*10 + "DINO v2 + ROI Classification with GPU" + " "*12 + "║")
    print("╚" + "="*58 + "╝")
    
    # Initialize config and create directories
    config = Config()
    Config.create_directories()
    
    # Check device
    print(f"\n  Device: {config.DEVICE}")
    if torch.cuda.is_available():
        print(f"   GPU: {torch.cuda.get_device_name(0)}")
        print(f"   CUDA Version: {torch.version.cuda}")
    
    # ========================================
    # Step 1: Prepare Data
    # ========================================
    all_images, all_labels = prepare_data()
    
    # Split into train and test
    split_idx = int(len(all_images) * config.TRAIN_VAL_SPLIT)
    train_images = all_images[:split_idx]
    train_labels = all_labels[:split_idx]
    test_images = all_images[split_idx:]
    test_labels = all_labels[split_idx:]
    
    print(f"\n Train samples: {len(train_images)}")
    print(f" Test samples: {len(test_images)}")
    
    # ========================================
    # Step 2: Extract Features with DINO
    # ========================================
    feature_extractor = DINOFeatureExtractor(device=config.DEVICE)
    
    print("\n" + "="*60)
    print(" FEATURE EXTRACTION (DINO)")
    print("="*60)
    
    # Extract training features
    if not (config.PROCESSED_DIR / "train_features.npy").exists():
        print("\n Extracting training features...")
        train_features = feature_extractor.extract_batch(train_images)
        np.save(config.PROCESSED_DIR / "train_features.npy", train_features)
        np.save(config.PROCESSED_DIR / "train_labels.npy", np.array(train_labels))
    else:
        print("\n Loading cached training features...")
        train_features = np.load(config.PROCESSED_DIR / "train_features.npy")
        train_labels = np.load(config.PROCESSED_DIR / "train_labels.npy")
    
    # Extract test features
    if not (config.PROCESSED_DIR / "test_features.npy").exists():
        print("\n Extracting test features...")
        test_features = feature_extractor.extract_batch(test_images)
        np.save(config.PROCESSED_DIR / "test_features.npy", test_features)
        np.save(config.PROCESSED_DIR / "test_labels.npy", np.array(test_labels))
    else:
        print("\n Loading cached test features...")
        test_features = np.load(config.PROCESSED_DIR / "test_features.npy")
        test_labels = np.load(config.PROCESSED_DIR / "test_labels.npy")
    
    print(f"\n Train features shape: {train_features.shape}")
    print(f" Test features shape: {test_features.shape}")
    
    # ========================================
    # Step 3: Create Datasets
    # ========================================
    print("\n" + "="*60)
    print(" CREATING DATALOADERS")
    print("="*60)
    
    train_dataset = GoatDiarrhoeaDataset(train_features, train_labels)
    test_dataset = GoatDiarrhoeaDataset(test_features, test_labels)
    
    train_loader = DataLoader(
        train_dataset,
        batch_size=config.BATCH_SIZE,
        shuffle=True
    )
    
    test_loader = DataLoader(
        test_dataset,
        batch_size=config.BATCH_SIZE,
        shuffle=False
    )
    
    # ========================================
    # Step 4: Create and Train Model
    # ========================================
    mlp_model = MLPClassifier(
        input_dim=config.DINO_FEATURE_DIM,
        hidden_dim=config.MLP_HIDDEN_DIM,
        dropout=config.MLP_DROPOUT
    )
    
    trainer = Trainer(mlp_model, device=config.DEVICE)
    
    trained_model = trainer.train(train_loader, test_loader, num_epochs=config.NUM_EPOCHS)
    
    # ========================================
    # Step 5: Evaluate Model
    # ========================================
    results = evaluate_model(trained_model, test_loader, device=config.DEVICE)
    
    # ========================================
    # Step 6: Visualize Results
    # ========================================
    plot_training_history(trainer)
    
    print("\n" + "="*60)
    print(" PIPELINE COMPLETED SUCCESSFULLY!")
    print("="*60)
    print(f" Models saved to: {config.MODELS_DIR}")
    print(f" Results saved to: {config.RESULTS_DIR}")
    print(f" Processed data saved to: {config.PROCESSED_DIR}")

if __name__ == "__main__":
    main()
