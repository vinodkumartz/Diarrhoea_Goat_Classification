#!/usr/bin/env python3
"""
🐐 Goat Diarrhoea Detection - Quick Start Guide
New user? Start here!
"""

import sys
from pathlib import Path

def print_banner():
    print("\n")
    print("╔" + "="*60 + "╗")
    print("║" + " "*8 + "🐐 GOAT DIARRHOEA DETECTION - QUICK START" + " "*10 + "║")
    print("╚" + "="*60 + "╝")

def print_section(title, number):
    print(f"\n{'='*60}")
    print(f"📌 STEP {number}: {title}")
    print(f"{'='*60}")

def guide():
    print_banner()
    
    # Step 1: Setup
    print_section("ENVIRONMENT SETUP", 1)
    print("""
Windows (PowerShell):
  1. Create virtual environment:
     python -m venv goat_env
  
  2. Activate it:
     .\\goat_env\\Scripts\\Activate.ps1
  
  3. Install dependencies:
     pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 \\
         --index-url https://download.pytorch.org/whl/cu118
     pip install timm pillow scikit-learn opencv-python matplotlib pyyaml

Linux/Mac:
  1. Create virtual environment:
     python -m venv goat_env
  
  2. Activate it:
     source goat_env/bin/activate
  
  3. Install dependencies:
     pip install -r requirements.txt
""")
    
    # Step 2: Verify Installation
    print_section("VERIFY INSTALLATION", 2)
    print("""
Run the test suite:
  python test_pipeline.py

Expected output:
  ✅ ALL TESTS PASSED! Pipeline is ready to use.
""")
    
    # Step 3: Training (if needed)
    print_section("TRAINING (Optional - Model Already Trained)", 3)
    print("""
A trained model already exists. To retrain:
  python goat_diarrhea_pipeline.py

This will:
  1. Load 2,915 images (1,556 diseased + 1,359 healthy)
  2. Extract DINO features (~8 minutes on GPU)
  3. Train MLP classifier (~2 minutes)
  4. Generate evaluation metrics and visualizations

Expected results:
  ✅ Accuracy: 100%
  ✅ Precision: 100%
  ✅ Recall: 100%
  ✅ F1-Score: 100%
""")
    
    # Step 4: Single Image Prediction
    print_section("PREDICT ON SINGLE IMAGE", 4)
    print("""
Predict disease status for one image:
  python goat_inference.py --image "path/to/image.jpg"

Example:
  python goat_inference.py --image "data/Goat/Healthy_Goat/IMG001.jpg"

Output:
  ✅ Prediction: Healthy
     Confidence: 0.9970
     Healthy Probability: 0.9970
     Diarrhoea Probability: 0.0030
""")
    
    # Step 5: Batch Predictions
    print_section("BATCH PROCESSING", 5)
    print("""
Get predictions for all images in a folder:
  python goat_inference.py --batch "path/to/folder"

Example:
  python goat_inference.py --batch "data/Goat/Healthy_Goat"

Output:
  - Console summary (healthy/diarrhoea counts)
  - inference_results.json (detailed results)
""")
    
    # Step 6: Batch Analysis
    print_section("DETAILED ANALYSIS", 6)
    print("""
Analyze results with statistics and visualizations:
  python batch_analysis.py --batch "path/to/folder"

Example:
  python batch_analysis.py --batch "data/Goat/Healthy_Goat"

Outputs:
  - batch_analysis.json (detailed results)
  - batch_analysis.png (charts and statistics)
""")
    
    # File Descriptions
    print_section("FILES & DIRECTORIES", 7)
    print("""
Main Scripts:
  ├── goat_diarrhea_pipeline.py  → Training script
  ├── goat_inference.py          → Single/batch predictions
  ├── batch_analysis.py          → Detailed analysis
  ├── test_pipeline.py           → Run tests
  └── quick_start.py             → This file

Data:
  └── data/Goat/
      ├── Healthy_Goat/          (1,359 images)
      └── Diarrhoea_Goat/        (1,556 images)

Models & Results:
  ├── models/                    → Trained model weights
  ├── processed_data/            → Cached DINO features
  └── results/                   → Evaluation metrics & plots
""")
    
    # Troubleshooting
    print_section("TROUBLESHOOTING", 8)
    print("""
❌ "CUDA not available"
  → Check GPU: nvidia-smi
  → Use CPU (slower): Configure DEVICE in code

❌ "Out of memory"
  → Reduce BATCH_SIZE: 32 → 16 in Config
  → Clear cache: python -c "import torch; torch.cuda.empty_cache()"

❌ "Module not found"
  → Reinstall: pip install -r requirements.txt
  → Verify venv: which python (Linux) or where python (Windows)

❌ "Model not found"
  → Train first: python goat_diarrhea_pipeline.py
  → Check models/ directory exists

❌ "Images not found"
  → Verify data/Goat/ exists
  → Check image format (.jpg, .png, .jpeg)
""")
    
    # Performance Tips
    print_section("PERFORMANCE TIPS", 9)
    print("""
✅ First run slower due to DINO model download (~350 MB)
   → Cached after first run

✅ Feature extraction uses GPU efficiently
   → ~5.5 images/second on T400

✅ Inference is very fast
   → ~1000 images/second on T400

✅ Rerun training to use cached features
   → Skip feature extraction, improves speed

✅ Use SSD for faster I/O
   → NVMe recommended for large datasets
""")
    
    # Documentation
    print_section("DETAILED DOCUMENTATION", 10)
    print("""
Full documentation: README.md

Topics covered:
  - Architecture overview
  - Configuration options
  - Fine-tuning DINO
  - Advanced usage
  - Performance optimization
  - References & citations
""")
    
    # Next Steps
    print_section("NEXT STEPS", 11)
    print("""
1. Run tests:
   python test_pipeline.py

2. Try inference on sample images:
   python goat_inference.py --image data/Goat/Healthy_Goat/sample.jpg

3. Analyze a batch:
   python batch_analysis.py --batch data/Goat/Healthy_Goat

4. Read full documentation:
   README.md

5. Customize for your needs:
   Edit Config class in goat_diarrhea_pipeline.py
""")
    
    # Support
    print_section("SYSTEM INFO", 12)
    print("""
Current setup:
  ✅ GPU: NVIDIA T400 4GB
  ✅ CUDA: 11.8
  ✅ PyTorch: 2.7.1
  ✅ Python: 3.10.0
  ✅ Platform: Windows 11
""")
    
    print("\n" + "="*60)
    print("✅ READY TO GO! Start with: python test_pipeline.py")
    print("="*60 + "\n")

if __name__ == "__main__":
    guide()
