🐐 GOAT DIARRHOEA DETECTION - COMMAND REFERENCE
================================================

═══════════════════════════════════════════════════════════════════════════════
🚀 GETTING STARTED
═══════════════════════════════════════════════════════════════════════════════

1. Initial Setup:
   PC:\> python -m venv goat_env
   PC:\> .\goat_env\Scripts\Activate.ps1
   (goat_env) PC:\> pip install torch==2.7.1 torchvision==0.22.1 torchaudio==2.7.1 \
                     --index-url https://download.pytorch.org/whl/cu118
   (goat_env) PC:\> pip install timm pillow scikit-learn opencv-python matplotlib pyyaml

2. Quick Start Guide:
   (goat_env) PC:\> python quick_start.py

3. Verify System:
   (goat_env) PC:\> python test_pipeline.py

═══════════════════════════════════════════════════════════════════════════════
📊 INFERENCE & PREDICTIONS
═══════════════════════════════════════════════════════════════════════════════

Single Image Prediction:
  (goat_env) PC:\> python goat_inference.py --image "data/Goat/Healthy_Goat/IMG001.jpg"
  
  Output:
    ✅ Prediction: Healthy
       Confidence: 0.9970
       Healthy Probability: 0.9970
       Diarrhoea Probability: 0.0030

Batch Predictions:
  (goat_env) PC:\> python goat_inference.py --batch "data/Goat/Healthy_Goat"
  
  Output:
    - Console summary with healthy/diarrhoea counts
    - inference_results.json with detailed predictions

Test Different Directories:
  (goat_env) PC:\> python goat_inference.py --batch "data/Goat/Diarrhoea_Goat"
  (goat_env) PC:\> python goat_inference.py --batch "C:/path/to/custom/images"

═══════════════════════════════════════════════════════════════════════════════
📈 ANALYSIS & STATISTICS
═══════════════════════════════════════════════════════════════════════════════

Batch Analysis (Statistics + Visualizations):
  (goat_env) PC:\> python batch_analysis.py --batch "data/Goat/Healthy_Goat"
  
  Outputs:
    - batch_analysis.json (detailed results and predictions)
    - batch_analysis.png (charts: distribution, confidence, probabilities)

Analyze Entire Dataset:
  (goat_env) PC:\> python batch_analysis.py --batch "data/Goat"

Custom Output Filename:
  (goat_env) PC:\> python batch_analysis.py --batch "data/Goat/Healthy_Goat" \
                    --output "healthy_results.json"

Compare Two Result Sets:
  (goat_env) PC:\> python batch_analysis.py --compare "results1.json" "results2.json"

═══════════════════════════════════════════════════════════════════════════════
🎓 TRAINING & MODEL DEVELOPMENT
═══════════════════════════════════════════════════════════════════════════════

Train New Model (uses cached features if available):
  (goat_env) PC:\> python goat_diarrhea_pipeline.py
  
  This will:
    1. Load data (2,915 images)
    2. Extract/load cached DINO features
    3. Train MLP classifier
    4. Evaluate on test set
    5. Save results and visualizations
    
  Expected Output:
    ✅ Training history saved
    ✅ Best model saved
    ✅ Evaluation results: 100% accuracy

Force Re-extract Features (delete cache first):
  (goat_env) PC:\> Remove-Item "processed_data" -Recurse
  (goat_env) PC:\> python goat_diarrhea_pipeline.py

═══════════════════════════════════════════════════════════════════════════════
🧪 TESTING & VALIDATION
═══════════════════════════════════════════════════════════════════════════════

Run Full Test Suite:
  (goat_env) PC:\> python test_pipeline.py
  
  Tests performed:
    ✅ TEST 1: CUDA Configuration
    ✅ TEST 2: Dependencies
    ✅ TEST 3: Data Availability
    ✅ TEST 4: Trained Models
    ✅ TEST 5: Cached Features
    ✅ TEST 6: Evaluation Results
    ✅ TEST 7: Inference

Verify GPU:
  (goat_env) PC:\> python -c "import torch; print(f'GPU: {torch.cuda.is_available()}')"

Check PyTorch Version:
  (goat_env) PC:\> python -c "import torch; print(torch.__version__)"

Display NVIDIA GPU Info:
  PC:\> nvidia-smi

═══════════════════════════════════════════════════════════════════════════════
📁 FILE MANAGEMENT
═══════════════════════════════════════════════════════════════════════════════

View Project Structure:
  (goat_env) PC:\> Get-ChildItem -Recurse -Name | Sort-Object

List All Images:
  PC:\> Get-ChildItem -Path "data/Goat" -Include "*.jpg" -Recurse | Measure-Object

Count Images by Category:
  PC:\> (Get-ChildItem -Path "data/Goat/Healthy_Goat" -Include "*.jpg" -Recurse).Count
  PC:\> (Get-ChildItem -Path "data/Goat/Diarrhoea_Goat" -Include "*.jpg" -Recurse).Count

View Results:
  (goat_env) PC:\> Get-Content "results/evaluation_results.json"

View Last Prediction Results:
  (goat_env) PC:\> Get-Content "inference_results.json"

═══════════════════════════════════════════════════════════════════════════════
🔧 TROUBLESHOOTING COMMANDS
═══════════════════════════════════════════════════════════════════════════════

Check CUDA Support:
  (goat_env) PC:\> python -c "import torch; print(torch.cuda.is_available())"
  (goat_env) PC:\> python -c "import torch; print(torch.cuda.get_device_name(0))"
  (goat_env) PC:\> python -c "import torch; print(torch.cuda.get_device_properties(0))"

Check Python Environment:
  PC:\> python --version
  PC:\> where python

Verify Virtual Environment:
  PC:\> .\goat_env\Scripts\Activate.ps1
  (goat_env) PC:\> python -c "import sys; print(sys.executable)"

Check Disk Space:
  PC:\> Get-Volume

Monitor GPU During Training:
  PC:\> nvidia-smi -l 1  (updates every 1 second)

Clear GPU Cache:
  (goat_env) PC:\> python -c "import torch; torch.cuda.empty_cache()"

═══════════════════════════════════════════════════════════════════════════════
📊 TYPICAL WORKFLOW
═══════════════════════════════════════════════════════════════════════════════

1. First Time Setup:
   .\goat_env\Scripts\Activate.ps1
   pip install -r requirements.txt
   python test_pipeline.py
   python quick_start.py

2. Making Predictions:
   .\goat_env\Scripts\Activate.ps1
   python goat_inference.py --image "path/to/image.jpg"
   python goat_inference.py --batch "path/to/folder"

3. Analyzing Results:
   .\goat_env\Scripts\Activate.ps1
   python batch_analysis.py --batch "path/to/folder"

4. Retraining (Optional):
   .\goat_env\Scripts\Activate.ps1
   python goat_diarrhea_pipeline.py
   python test_pipeline.py

═══════════════════════════════════════════════════════════════════════════════
🚦 OUTPUT EXAMPLES
═══════════════════════════════════════════════════════════════════════════════

Single Image Prediction Output:
─────────────────────────────────────────────────────────────────────────────
Loading DINO feature extractor...
Loading MLP model from models\best_mlp_classifier.pth...
✅ Models loaded successfully!

📊 Predicting for: data/Goat/Healthy_Goat/IMG001.jpg

✅ Prediction: Healthy
   Confidence: 0.9970
   Healthy Probability: 0.9970
   Diarrhoea Probability: 0.0030
─────────────────────────────────────────────────────────────────────────────

Test Suite Output:
─────────────────────────────────────────────────────────────────────────────
✅ PyTorch Version: 2.7.1+cu118
✅ CUDA Available: True
✅ GPU Name: NVIDIA T400 4GB
✅ CUDA Version: 11.8
✅ GPU Memory: 4.29 GB

[... more test results ...]

📊 Overall: 7/7 tests passed
✅ ALL TESTS PASSED! Pipeline is ready to use.
─────────────────────────────────────────────────────────────────────────────

Training Output:
─────────────────────────────────────────────────────────────────────────────
📊 DATA PREPARATION
✅ Diarrhoea images: 1556
✅ Healthy images: 1359

🧠 FEATURE EXTRACTION (DINO)
📥 Extracting training features...
Extracting features: 100%|█████████| 2332/2332 [07:05<00:00, 5.49it/s]

🎓 TRAINING
Epoch 1/50
  Train Loss: 0.1218
  Val Loss: 0.0108
  Val Acc: 1.0000
  ✅ Best model saved! Val Acc: 1.0000

[... more epochs ...]

📈 EVALUATION
✅ Accuracy: 1.0000
✅ Precision: 1.0000
✅ Recall: 1.0000
✅ F1-Score: 1.0000
✅ AUC-ROC: 1.0000
─────────────────────────────────────────────────────────────────────────────

═══════════════════════════════════════════════════════════════════════════════
💾 OUTPUT FILES
═══════════════════════════════════════════════════════════════════════════════

After Running Inference:
  • inference_results.json - Detailed predictions for all images
  • batch_analysis.json - Analysis results (if using batch_analysis.py)
  • batch_analysis.png - Visualization charts

After Running Training:
  • models/best_mlp_classifier.pth - Trained model weights
  • processed_data/train_features.npy - Feature cache
  • processed_data/test_features.npy - Feature cache
  • results/evaluation_results.json - Evaluation metrics
  • results/training_history.png - Loss/accuracy plots

═══════════════════════════════════════════════════════════════════════════════
📝 QUICK REFERENCE
═══════════════════════════════════════════════════════════════════════════════

Setup:
  python -m venv goat_env
  .\goat_env\Scripts\Activate.ps1

Single Prediction:
  python goat_inference.py --image "image.jpg"

Batch Prediction:
  python goat_inference.py --batch "folder"

Analyze Batch:
  python batch_analysis.py --batch "folder"

Train Model:
  python goat_diarrhea_pipeline.py

Run Tests:
  python test_pipeline.py

Quick Start:
  python quick_start.py

═══════════════════════════════════════════════════════════════════════════════

Always activate virtual environment first:
  .\goat_env\Scripts\Activate.ps1

For help and documentation:
  python quick_start.py
  README.md
  SUMMARY.md
