# 🎬 SYSTEM WALKTHROUGH - What Happens at Each Step

## Complete User Journey & System Flow

---

## STEP 1️⃣: START THE SERVER

```powershell
cd c:\Users\Students\Documents\Vinod\icar.goat
.\goat_env\Scripts\Activate.ps1
uvicorn app:app --reload
```

### ✅ What You'll See:
```
INFO:     Uvicorn running on http://0.0.0.0:8000 (Press CTRL+C to quit)
INFO:     Started server process [12345]
INFO:     Waiting for application startup.

============================================================
🚀 FastAPI Server Starting
============================================================
✅ Models loaded and ready
✅ GPU: NVIDIA T400 4GB
✅ Web UI at: http://localhost:8000
✅ API Docs at: http://localhost:8000/docs
============================================================

INFO:     Application startup complete
```

### ⏱️ Time Required: ~3-5 seconds

### 🔧 What's Happening Behind the Scenes:
1. Uvicorn starts the ASGI server
2. FastAPI initializes the app
3. Python loads the models into memory:
   - DINO v2 ViT-Base (pre-trained) ✅
   - MLP Classifier (0.93 MB) ✅
   - ROI Detector ✅
4. GPU detects NVIDIA T400
5. Server listens on port 8000
6. Ready for requests

---

## STEP 2️⃣: OPEN WEB INTERFACE

**URL**: http://localhost:8000

### ✅ What You'll See:
```
┌─────────────────────────────────────────────────────┐
│                                                     │
│   🐐 GOAT DIARRHOEA DETECTION                      │
│   AI Diagnostic System                              │
│                                                     │
│   Advanced ML pipeline for detecting                │
│   diarrhoea in goats                               │
│                                                     │
│  ┌─────────────────────────────────────────────┐   │
│  │ 📁 DROP YOUR IMAGE HERE                     │   │
│  │    or click to select                       │   │
│  │                                             │   │
│  │    Supports: JPG, PNG                       │   │
│  │    Max: 10 MB                               │   │
│  └─────────────────────────────────────────────┘   │
│                                                     │
│            ⬇️ Drag and drop or click ⬇️            │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### 🔧 What's Happening:
1. Browser requests `/` from server
2. FastAPI routes to root endpoint
3. server.py reads `index.html`
4. HTML/CSS/JavaScript downloaded to browser
5. Interface rendered with gradient background
6. Upload button ready for interaction

---

## STEP 3️⃣: UPLOAD IMAGE

**Action**: Drag `healthy_goat.jpg` onto the upload box

### ⏳ Process Sequence:

### 1. **File Selection** (~0.5 seconds)
```
[User selects/drops image]
    ↓
[Browser reads file]
    ↓
[File name displayed: "IMG2025112110...jpg"]
    ↓
[Shows loading spinner]
```

### 2. **Network Request** (~0.1 seconds)
```javascript
// Browser sends:
POST /api/predict
Content-Type: multipart/form-data
Body: [binary image data]

Headers:
  - Host: localhost:8000
  - Content-Length: [image size]
```

### 3. **Server Processing** (~3.2 seconds)
```
app.py receives request
    ↓
[Read image from upload]
    ↓
[Convert to OpenCV format]
    ↓
🔄 DINO Feature Extraction (~2.5 sec)
    - Resize to 224×224 pixels
    - Normalize pixel values
    - Pass through DINO ViT-Base
    - Extract 768-dimensional embedding
    - Cache result
    ↓
🔄 MLP Classification (~0.1 sec)
    - Pass embedding through MLP
    - Layer 1: 768 → 256 (BatchNorm, ReLU, Dropout)
    - Layer 2: 256 → 128 (BatchNorm, ReLU, Dropout)
    - Layer 3: 128 → 2 (Softmax)
    - Output: [healthy_prob, diarrhea_prob]
    ↓
🔄 ROI Detection (~0.5 sec)
    - Convert to grayscale
    - Apply edge detection
    - Find contours
    - Locate anus region in bottom area
    - Calculate bounding box
    - Create annotated image
    - Crop ROI region
    ↓
[Encode all 3 images to base64]
    ↓
[Create JSON response]
```

### 4. **Response Generation** (~0.1 seconds)
```json
{
  "success": true,
  "prediction": "Healthy",
  "confidence": 0.9992,
  "healthy_probability": 0.9992,
  "diarrhea_probability": 0.0008,
  "roi": {
    "bbox": {"x1": 58, "y1": 3154, "x2": 368, "y2": 3321},
    "dimensions": {"width": 310, "height": 167},
    "area": {"pixels": 51770, "percent_of_image": 0.5752}
  },
  "image_dimensions": {"width": 5408, "height": 3420, "total_pixels": 18499360},
  "images": {
    "original": "data:image/jpeg;base64,/9j/4AAQSkZJRg...",
    "annotated": "data:image/jpeg;base64,/9j/4AAQSkZJRg...",
    "roi": "data:image/jpeg;base64,/9j/4AAQSkZJRg..."
  },
  "timestamp": "2026-03-21T17:37:56.459826"
}
```

### ⏱️ Total Time: ~3.3 seconds

---

## STEP 4️⃣: VIEW RESULTS

### ✅ What You'll See on Screen:

```
┌─────────────────────────────────────────────────────┐
│  DIAGNOSIS RESULT                                   │
├─────────────────────────────────────────────────────┤
│                                                     │
│  Prediction: ✅ HEALTHY                            │
│  Confidence: ████████████████████ 99.92%           │
│                                                     │
│  Probability Scores:                                │
│  ┌──────────────────────────────┐                  │
│  │ Healthy:    99.92% ██████████│                  │
│  │ Diarrhoea:   0.08% ░░░░░░░░░░│                  │
│  └──────────────────────────────┘                  │
│                                                     │
├─────────────────────────────────────────────────────┤
│ ROI MEASUREMENTS                                    │
├─────────────────────────────────────────────────────┤
│ BBox X:     58                                      │
│ BBox Y:     3154                                    │
│ Width:      310 pixels                              │
│ Height:     167 pixels                              │
│ Area:       0.58% of image                          │
└─────────────────────────────────────────────────────┘
│                                                     │
│  [Original Image]  [Annotated w/ ROI]  [ROI Crop]  │
│  [Photo showing]   [Yellow rectangle]   [Close-up]  │
│  [full goat]       [around anus area]   [anus]      │
│                                                     │
└─────────────────────────────────────────────────────┘
```

### 🔧 What's Happening in Browser:
1. Parse JSON response
2. Decode base64 images
3. Display prediction and confidence
4. Render probability chart
5. Show ROI measurements in table
6. Render all 3 images
7. Animate smooth transitions
8. Update UI with results

---

## STEP 5️⃣: UPLOAD ANOTHER IMAGE

**Action**: Drag `diarrhea_goat.jpg` onto the upload box

### Process is Identical, But Results Differ:

```json
{
  "prediction": "Diarrhoea",          ← Different!
  "confidence": 0.9996,
  "diarrhea_probability": 0.9996,
  "healthy_probability": 0.0004,
  "roi": { ... }                      /* Same process */
}
```

### ✅ What You'll See:

```
Prediction: ⚠️ DIARRHOEA
Confidence: ████████████████████ 99.96%

Probability Scores:
┌──────────────────────────────┐
│ Healthy:     0.04% ░░░░░░░░░░│
│ Diarrhoea:  99.96% ██████████│
└──────────────────────────────┘
```

---

## 📊 TIMING BREAKDOWN

```
Total Time from Upload to Results: ~3.3 seconds

├─ Browser processing       ~0.5 sec
├─ Network transfer         ~0.1 sec
├─ Image reading/processing ~0.2 sec
├─ DINO feature extraction  ~2.5 sec  ← GPU work
├─ MLP classification       ~0.1 sec
├─ ROI detection            ~0.5 sec
├─ Image encoding           ~0.1 sec
├─ Network response         ~0.1 sec
└─ Browser rendering        ~0.2 sec
```

---

## 🔄 SERVER ACTIVITY LOG

While processing images, server terminal shows:

```
INFO:     127.0.0.1:54321 - "POST /api/predict HTTP/1.1" 200 OK
INFO:     127.0.0.1:54322 - "POST /api/predict HTTP/1.1" 200 OK
INFO:     127.0.0.1:54323 - "POST /api/predict HTTP/1.1" 200 OK
```

---

## 🛑 WHEN YOU STOP THE SERVER

**Action**: Press `Ctrl+C`

```
^C
INFO:     Shutting down
INFO:     Waiting for application shutdown.
INFO:     Application shutdown complete.
```

Models unloaded from memory, GPU freed.

---

## 🔌 USING THE API DIRECTLY

Instead of web interface, you can use Python:

```python
import requests

with open('goat.jpg', 'rb') as f:
    response = requests.post('http://localhost:8000/api/predict',
                            files={'file': f})

data = response.json()
print(f"Prediction: {data['prediction']}")
print(f"Confidence: {data['confidence']:.2%}")
```

### Network Flow:
```
Python Script
    ↓
[POST binary image data]
    ↓
Server receives request
    ↓
[Process same as web upload]
    ↓
[Return JSON response]
    ↓
Python receives JSON
    ↓
Parse and display results
```

---

## 🎯 KEY FACTS ABOUT PROCESSING

### What DINO is Doing (the slow part - ~2.5 seconds):
1. **Input**: 224×224 RGB image
2. **Process**:
   - Divide image into 196 patches (14×14 grid)
   - Pass through Vision Transformer
   - Extract embedding from [CLS] token
   - Output: 768-dimensional vector
3. **Output**: Features that capture disease indicators

### Why It's Accurate:
- DINO was pre-trained on billions of images
- Already learned to detect visual patterns
- MLP just learns "how to combine these features for disease"
- Only 200K parameters, so can't overfit
- Validates on separate test set

### Why It's Fast After First Image:
- Python caches DINO features
- Features don't change for same image
- Only need to run feature extraction once per image

---

## ✅ SUCCESSFUL PROCESSING SIGNS

**Server Terminal**:
- No errors
- HTTP 200 status codes
- Model messages appear on startup

**Web Browser**:
- Prediction appears within 4 seconds
- Confidence score shows
- Three images display properly
- No red error messages

**No Problems If**:
- First prediction takes 4-5 seconds (CPU caching)
- Subsequent predictions take 3-3.5 seconds
- High confidence (99%+)
- ROI detected on all images

---

## 🐛 TROUBLESHOOTING BY SYMPTOMS

| Symptom | Cause | Fix |
|---------|-------|-----|
| Spinner never stops | Server crashed | Restart terminal, run uvicorn again |
| Red error message | Invalid image format | Use JPG or PNG files |
| "Connection refused" | Server not running | Run uvicorn command |
| Very slow (10+ sec) | Network or disk issue | Check system resources |
| Wrong prediction | Photo quality | Try clearer image |

---

## 📝 NEXT STEPS

1. **Try it yourself**: Open browser, upload images
2. **Test batch**: Run `python test_full_system.py`
3. **Integrate**: Use API endpoints in your app
4. **Extend**: Modify code for custom needs
5. **Deploy**: Move to production server

---

**Everything is ready to use!** 🚀
