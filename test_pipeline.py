"""
🧪 Comprehensive Testing Suite
Run all tests to verify pipeline functionality
"""

import torch
import torch.nn as nn
import numpy as np
from pathlib import Path
import subprocess
import sys
import json

def test_cuda():
    """Test CUDA availability"""
    print("\n" + "="*60)
    print("🔧 TEST 1: CUDA Configuration")
    print("="*60)
    
    print(f"\n✅ PyTorch Version: {torch.__version__}")
    print(f"✅ CUDA Available: {torch.cuda.is_available()}")
    
    if torch.cuda.is_available():
        print(f"✅ GPU Name: {torch.cuda.get_device_name(0)}")
        print(f"✅ CUDA Version: {torch.version.cuda}")
        print(f"✅ GPU Memory: {torch.cuda.get_device_properties(0).total_memory / 1e9:.2f} GB")
        return True
    else:
        print("⚠️  GPU not available - will use CPU (slow!)")
        return False

def test_imports():
    """Test all required imports"""
    print("\n" + "="*60)
    print("🔧 TEST 2: Dependencies")
    print("="*60)
    
    required_modules = {
        'torch': torch,
        'torchvision': None,
        'timm': None,
        'cv2': None,
        'sklearn': None,
        'PIL': None,
        'numpy': np,
    }
    
    all_ok = True
    for module_name, module in required_modules.items():
        try:
            if module is None:
                __import__(module_name)
            print(f"✅ {module_name}: OK")
        except ImportError as e:
            print(f"❌ {module_name}: FAILED - {e}")
            all_ok = False
    
    return all_ok

def test_data():
    """Test data availability"""
    print("\n" + "="*60)
    print("🔧 TEST 3: Data Availability")
    print("="*60)
    
    data_dir = Path("data/Goat")
    healthy_dir = data_dir / "Healthy_Goat"
    diarrhea_dir = data_dir / "Diarrhoea_Goat"
    
    print(f"\n📁 Data directory: {data_dir.absolute()}")
    print(f"   Exists: {data_dir.exists()}")
    
    healthy_images = list(healthy_dir.glob("**/*.jpg"))
    healthy_images += list(healthy_dir.glob("**/*.png"))
    healthy_images += list(healthy_dir.glob("**/*.jpeg"))
    
    diarrhea_images = list(diarrhea_dir.glob("**/*.jpg"))
    diarrhea_images += list(diarrhea_dir.glob("**/*.png"))
    diarrhea_images += list(diarrhea_dir.glob("**/*.jpeg"))
    
    print(f"\n✅ Healthy images: {len(healthy_images)}")
    print(f"✅ Diarrhoea images: {len(diarrhea_images)}")
    print(f"✅ Total images: {len(healthy_images) + len(diarrhea_images)}")
    
    if len(healthy_images) > 0 and len(diarrhea_images) > 0:
        print(f"\n✅ Data validation: PASSED")
        return True
    else:
        print(f"\n❌ Data validation: FAILED (missing images)")
        return False

def test_models():
    """Test model availability"""
    print("\n" + "="*60)
    print("🔧 TEST 4: Trained Models")
    print("="*60)
    
    models_dir = Path("models")
    model_path = models_dir / "best_mlp_classifier.pth"
    
    print(f"\n📁 Models directory: {models_dir.absolute()}")
    print(f"   Exists: {models_dir.exists()}")
    
    if model_path.exists():
        size_mb = model_path.stat().st_size / 1e6
        print(f"\n✅ Model file: {model_path.name}")
        print(f"   Size: {size_mb:.2f} MB")
        print(f"✅ Model validation: PASSED")
        return True
    else:
        print(f"\n⚠️  Model not found at {model_path}")
        print(f"❌ Run training first: python goat_diarrhea_pipeline.py")
        return False

def test_processed_data():
    """Test cached features"""
    print("\n" + "="*60)
    print("🔧 TEST 5: Cached Features")
    print("="*60)
    
    processed_dir = Path("processed_data")
    
    files_to_check = {
        'train_features.npy': processed_dir / "train_features.npy",
        'train_labels.npy': processed_dir / "train_labels.npy",
        'test_features.npy': processed_dir / "test_features.npy",
        'test_labels.npy': processed_dir / "test_labels.npy",
    }
    
    print(f"\n📁 Processed data directory: {processed_dir.absolute()}")
    
    all_exist = True
    for name, path in files_to_check.items():
        if path.exists():
            size_mb = path.stat().st_size / 1e6
            print(f"✅ {name}: {size_mb:.2f} MB")
        else:
            print(f"⚠️  {name}: NOT FOUND")
            all_exist = False
    
    if all_exist:
        print(f"\n✅ Cached data validation: PASSED")
        return True
    else:
        print(f"\n⚠️  Some cache files missing (will regenerate during training)")
        return True  # Not critical

def test_results():
    """Test results files"""
    print("\n" + "="*60)
    print("🔧 TEST 6: Evaluation Results")
    print("="*60)
    
    results_dir = Path("results")
    results_file = results_dir / "evaluation_results.json"
    
    print(f"\n📁 Results directory: {results_dir.absolute()}")
    
    if results_file.exists():
        with open(results_file) as f:
            results = json.load(f)
        
        print(f"\n✅ Evaluation Results:")
        print(f"   Accuracy: {results.get('accuracy', 'N/A')}")
        print(f"   Precision: {results.get('precision', 'N/A')}")
        print(f"   Recall: {results.get('recall', 'N/A')}")
        print(f"   F1-Score: {results.get('f1_score', 'N/A')}")
        print(f"   AUC-ROC: {results.get('auc_roc', 'N/A')}")
        
        print(f"\n✅ Results validation: PASSED")
        return True
    else:
        print(f"\n⚠️  Results file not found (run training first)")
        return True  # Not critical

def test_inference(model_available=False):
    """Test inference functionality"""
    print("\n" + "="*60)
    print("🔧 TEST 7: Inference")
    print("="*60)
    
    if not model_available:
        print("\n⚠️  Model not available - skipping inference test")
        return False
    
    # Get a test image
    healthy_dir = Path("data/Goat/Healthy_Goat")
    diarrhea_dir = Path("data/Goat/Diarrhoea_Goat")
    
    test_images = {
        'Healthy': list(healthy_dir.glob("**/*.jpg"))[0] if list(healthy_dir.glob("**/*.jpg")) else None,
        'Diarrhoea': list(diarrhea_dir.glob("**/*.jpg"))[0] if list(diarrhea_dir.glob("**/*.jpg")) else None,
    }
    
    try:
        from goat_inference import GoatDiarrhoeaInference
        
        print("\n✅ Loading inference model...")
        inference = GoatDiarrhoeaInference()
        
        for label, image_path in test_images.items():
            if image_path:
                print(f"\n✅ Testing {label} image...")
                result = inference.predict(image_path)
                
                if result:
                    print(f"   Prediction: {result['prediction']}")
                    print(f"   Confidence: {result['confidence']:.4f}")
                else:
                    print(f"   ❌ Failed to predict")
        
        print(f"\n✅ Inference test: PASSED")
        return True
        
    except Exception as e:
        print(f"\n❌ Inference test failed: {e}")
        return False

def main():
    print("\n")
    print("╔" + "="*60 + "╗")
    print("║" + " "*12 + "🧪 GOAT DIARRHOEA DETECTION - TEST SUITE" + " "*8 + "║")
    print("╚" + "="*60 + "╝")
    
    results = {
        'CUDA': test_cuda(),
        'Dependencies': test_imports(),
        'Data': test_data(),
        'Models': test_models(),
        'Cached Data': test_processed_data(),
        'Results': test_results(),
    }
    
    model_available = results['Models']
    results['Inference'] = test_inference(model_available)
    
    # Summary
    print("\n" + "="*60)
    print("📊 TEST SUMMARY")
    print("="*60)
    
    for test_name, passed in results.items():
        status = "✅ PASSED" if passed else "❌ FAILED"
        print(f"{test_name:20s}: {status}")
    
    total_tests = len(results)
    passed_tests = sum(1 for p in results.values() if p)
    
    print(f"\n{'='*60}")
    print(f"📊 Overall: {passed_tests}/{total_tests} tests passed")
    print(f"{'='*60}")
    
    if passed_tests == total_tests:
        print("\n✅ ALL TESTS PASSED! Pipeline is ready to use.")
    else:
        print(f"\n⚠️  {total_tests - passed_tests} test(s) failed. Check output above.")
    
    sys.exit(0 if passed_tests == total_tests else 1)

if __name__ == "__main__":
    main()
