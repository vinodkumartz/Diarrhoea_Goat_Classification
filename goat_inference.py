"""
🐐 Goat Diarrhoea Detection - Inference Script
Use trained DINO + MLP model for predictions
"""

import torch
import torch.nn as nn
import timm
from torchvision import transforms
from PIL import Image
import numpy as np
from pathlib import Path
import json
import argparse

# ============================================================================
# CONFIGURATION
# ============================================================================

class InferenceConfig:
    DEVICE = torch.device("cuda" if torch.cuda.is_available() else "cpu")
    DINO_MODEL = "vit_base_patch16_224.dino"
    DINO_INPUT_SIZE = 224
    DINO_FEATURE_DIM = 768
    MODELS_DIR = Path("models")
    
    MLP_HIDDEN_DIM = 256
    MLP_DROPOUT = 0.3

# ============================================================================
# MLP CLASSIFIER
# ============================================================================

class MLPClassifier(nn.Module):
    """MLP classifier for disease detection"""
    
    def __init__(self, input_dim=768, hidden_dim=256, dropout=0.3):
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
            
            nn.Linear(hidden_dim // 2, 2)
        )
    
    def forward(self, x):
        return self.net(x)

# ============================================================================
# INFERENCE PIPELINE
# ============================================================================

class GoatDiarrhoeaInference:
    """Inference pipeline for goat diarrhoea detection"""
    
    def __init__(self, model_path=None):
        self.device = InferenceConfig.DEVICE
        self.config = InferenceConfig()
        
        # Load DINO model
        print("Loading DINO feature extractor...")
        try:
            self.dino_model = timm.create_model(
                self.config.DINO_MODEL, pretrained=True
            )
        except:
            self.dino_model = timm.create_model(
                "vit_base_patch16_224", pretrained=True
            )
        
        self.dino_model = self.dino_model.to(self.device)
        self.dino_model.eval()
        
        # Image transform
        self.transform = transforms.Compose([
            transforms.Resize((self.config.DINO_INPUT_SIZE, self.config.DINO_INPUT_SIZE)),
            transforms.ToTensor(),
            transforms.Normalize(
                mean=[0.485, 0.456, 0.406],
                std=[0.229, 0.224, 0.225]
            )
        ])
        
        # Load MLP classifier
        self.mlp_model = MLPClassifier(
            input_dim=self.config.DINO_FEATURE_DIM,
            hidden_dim=self.config.MLP_HIDDEN_DIM,
            dropout=self.config.MLP_DROPOUT
        )
        
        model_path = model_path or self.config.MODELS_DIR / "best_mlp_classifier.pth"
        
        if Path(model_path).exists():
            print(f"Loading MLP model from {model_path}...")
            self.mlp_model.load_state_dict(torch.load(model_path, map_location=self.device))
        else:
            print(f"⚠️  Model not found at {model_path}")
            raise FileNotFoundError(f"Model not found: {model_path}")
        
        self.mlp_model = self.mlp_model.to(self.device)
        self.mlp_model.eval()
        
        print("✅ Models loaded successfully!")
    
    def extract_features(self, image_path):
        """Extract features from image"""
        try:
            img = Image.open(image_path).convert("RGB")
            img_tensor = self.transform(img).unsqueeze(0).to(self.device)
            
            with torch.no_grad():
                features = self.dino_model.forward_features(img_tensor)
                
                if isinstance(features, dict):
                    features = features.get('x', features)
                
                if features.dim() == 3:
                    features = features.mean(dim=1)
            
            return features.cpu().numpy()
        except Exception as e:
            print(f"Error extracting features: {e}")
            return None
    
    def predict(self, image_path):
        """Predict disease status for single image"""
        features = self.extract_features(image_path)
        
        if features is None:
            return None
        
        features_tensor = torch.FloatTensor(features).to(self.device)
        
        with torch.no_grad():
            outputs = self.mlp_model(features_tensor)
            probs = torch.softmax(outputs, dim=1)
            pred = torch.argmax(outputs, dim=1).item()
        
        pred_label = "Diarrhoea" if pred == 1 else "Healthy"
        confidence = probs[0][pred].item()
        
        return {
            'prediction': pred_label,
            'confidence': confidence,
            'healthy_prob': probs[0][0].item(),
            'diarrhea_prob': probs[0][1].item()
        }
    
    def predict_batch(self, image_paths):
        """Predict for multiple images"""
        results = []
        
        for img_path in image_paths:
            result = self.predict(img_path)
            if result:
                result['image_path'] = str(img_path)
                results.append(result)
        
        return results

# ============================================================================
# MAIN
# ============================================================================

def main():
    parser = argparse.ArgumentParser(
        description="Goat Diarrhoea Detection Inference"
    )
    parser.add_argument(
        "--image", type=str, help="Path to single image for prediction"
    )
    parser.add_argument(
        "--model", type=str, default=None, help="Path to trained model"
    )
    parser.add_argument(
        "--batch", type=str, help="Path to directory with images"
    )
    
    args = parser.parse_args()
    
    # Initialize inference
    inference = GoatDiarrhoeaInference(model_path=args.model)
    
    if args.image:
        print(f"\n📊 Predicting for: {args.image}")
        result = inference.predict(args.image)
        
        if result:
            print(f"\n✅ Prediction: {result['prediction']}")
            print(f"   Confidence: {result['confidence']:.4f}")
            print(f"   Healthy Probability: {result['healthy_prob']:.4f}")
            print(f"   Diarrhoea Probability: {result['diarrhea_prob']:.4f}")
    
    elif args.batch:
        print(f"\n📊 Predicting for directory: {args.batch}")
        image_paths = list(Path(args.batch).glob("**/*.jpg"))
        image_paths += list(Path(args.batch).glob("**/*.png"))
        image_paths += list(Path(args.batch).glob("**/*.jpeg"))
        
        results = inference.predict_batch(image_paths)
        
        print(f"\n✅ Processed {len(results)} images")
        
        # Summary
        diarrhea_count = sum(1 for r in results if r['prediction'] == 'Diarrhoea')
        healthy_count = len(results) - diarrhea_count
        
        print(f"\n📈 Summary:")
        print(f"   Healthy: {healthy_count} ({healthy_count/len(results)*100:.1f}%)")
        print(f"   Diarrhoea: {diarrhea_count} ({diarrhea_count/len(results)*100:.1f}%)")
        
        # Save results
        with open("inference_results.json", 'w') as f:
            json.dump(results, f, indent=4)
        print(f"\n📁 Results saved to inference_results.json")
    
    else:
        print("Please provide either --image or --batch argument")
        print("Example: python goat_inference.py --image path/to/image.jpg")

if __name__ == "__main__":
    main()
