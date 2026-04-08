"""
🐐 Goat Diarrhoea Detection - FastAPI Backend
REST API for disease detection with ROI visualization
"""

from fastapi import FastAPI, UploadFile, File, HTTPException
from fastapi.responses import JSONResponse, HTMLResponse
from fastapi.middleware.cors import CORSMiddleware
import torch
import cv2
import numpy as np
from PIL import Image
import io
import base64
from datetime import datetime
from pathlib import Path
import json

# Import custom modules
from goat_inference import GoatDiarrhoeaInference
from detailed_analysis import ROIDetector

# ============================================================================
# APP INITIALIZATION
# ============================================================================

app = FastAPI(
    title="🐐 Goat Diarrhoea Detection API",
    description="Advanced ML pipeline for detecting diarrhoea in goats",
    version="1.0.0"
)

# Enable CORS
app.add_middleware(
    CORSMiddleware,
    allow_origins=["*"],
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

# Initialize models (loading once at startup)
print("🔄 Initializing models...")
inference = GoatDiarrhoeaInference()
roi_detector = ROIDetector()
print("✅ Models loaded successfully!\n")

# ============================================================================
# UTILITY FUNCTIONS
# ============================================================================

def image_to_base64(image_array):
    """Convert numpy image to base64 string"""
    _, buffer = cv2.imencode('.jpg', image_array)
    image_base64 = base64.b64encode(buffer).decode('utf-8')
    return image_base64

def create_response_image(image_array, bbox, prediction, confidence):
    """Create visualization image with ROI boundary"""
    img = image_array.copy()
    x1, y1, x2, y2 = bbox
    
    # Draw rectangle
    color = (0, 255, 0) if prediction == "Healthy" else (0, 0, 255)
    thickness = 3
    cv2.rectangle(img, (x1, y1), (x2, y2), color, thickness)
    
    # Add text
    text = f"{prediction} ({confidence:.2%})"
    font = cv2.FONT_HERSHEY_SIMPLEX
    font_scale = 0.8
    font_thickness = 2
    
    text_size = cv2.getTextSize(text, font, font_scale, font_thickness)[0]
    text_x = max(10, x1)
    text_y = max(30, y1 - 10)
    
    # Background for text
    cv2.rectangle(img,
                 (text_x - 5, text_y - text_size[1] - 5),
                 (text_x + text_size[0] + 5, text_y + 5),
                 color, -1)
    
    # Draw text
    cv2.putText(img, text, (text_x, text_y),
               font, font_scale, (255, 255, 255), font_thickness)
    
    return img

# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.get("/")
async def root():
    """Serve the web interface"""
    try:
        with open("index.html", 'r', encoding='utf-8') as f:
            return HTMLResponse(content=f.read())
    except FileNotFoundError:
        return HTMLResponse(content="<h1>Web interface not found</h1>")

@app.post("/api/predict")
async def predict(file: UploadFile = File(...)):
    """
    Predict disease status and detect ROI
    
    Returns:
    - prediction: "Healthy" or "Diarrhoea"
    - confidence: confidence score (0-1)
    - healthy_prob: probability of being healthy
    - diarrhea_prob: probability of having diarrhoea
    - roi_bbox: bounding box (x1, y1, x2, y2)
    - roi_dimensions: width and height of detected ROI
    - roi_area_percent: ROI as percentage of image
    - original_image: base64 encoded original image
    - annotated_image: base64 encoded image with ROI boundary
    - roi_image: base64 encoded cropped ROI
    - timestamp: analysis timestamp
    """
    
    try:
        # Read uploaded file
        contents = await file.read()
        nparr = np.frombuffer(contents, np.uint8)
        img = cv2.imdecode(nparr, cv2.IMREAD_COLOR)
        
        if img is None:
            raise HTTPException(status_code=400, detail="Invalid image file")
        
        # Save temporarily for feature extraction
        temp_path = Path("temp_upload.jpg")
        cv2.imwrite(str(temp_path), img)
        
        # Get prediction
        result = inference.predict(str(temp_path))
        if result is None:
            raise HTTPException(status_code=500, detail="Prediction failed")
        
        # Detect ROI
        roi_img, bbox = roi_detector.detect_roi(str(temp_path))
        if bbox is None:
            raise HTTPException(status_code=500, detail="ROI detection failed")
        
        x1, y1, x2, y2 = bbox
        roi_width = x2 - x1
        roi_height = y2 - y1
        roi_area = roi_width * roi_height
        orig_h, orig_w = img.shape[:2]
        orig_area = orig_w * orig_h
        
        # Create annotated image
        annotated_img = create_response_image(img, bbox, result['prediction'], result['confidence'])
        
        # Convert images to base64
        img_base64 = image_to_base64(img)
        annotated_base64 = image_to_base64(annotated_img)
        roi_base64 = image_to_base64(roi_img) if roi_img is not None else None
        
        # Cleanup
        temp_path.unlink(missing_ok=True)
        
        # Prepare response
        response = {
            "success": True,
            "prediction": result['prediction'],
            "confidence": float(result['confidence']),
            "healthy_probability": float(result['healthy_prob']),
            "diarrhea_probability": float(result['diarrhea_prob']),
            
            # ROI Information
            "roi": {
                "bbox": {
                    "x1": int(x1),
                    "y1": int(y1),
                    "x2": int(x2),
                    "y2": int(y2),
                },
                "dimensions": {
                    "width": int(roi_width),
                    "height": int(roi_height),
                },
                "area": {
                    "pixels": int(roi_area),
                    "percent_of_image": float(roi_area / orig_area * 100),
                }
            },
            
            # Image dimensions
            "image_dimensions": {
                "width": orig_w,
                "height": orig_h,
                "total_pixels": orig_area,
            },
            
            # Images (base64 encoded)
            "images": {
                "original": f"data:image/jpeg;base64,{img_base64}",
                "annotated": f"data:image/jpeg;base64,{annotated_base64}",
                "roi": f"data:image/jpeg;base64,{roi_base64}" if roi_base64 else None,
            },
            
            "timestamp": datetime.now().isoformat(),
        }
        
        return response
        
    except Exception as e:
        raise HTTPException(status_code=500, detail=f"Error: {str(e)}")

@app.get("/api/info")
async def get_info():
    """Get system and model information"""
    return {
        "system": {
            "gpu_available": torch.cuda.is_available(),
            "gpu_name": torch.cuda.get_device_name(0) if torch.cuda.is_available() else "None",
            "cuda_version": torch.version.cuda,
            "pytorch_version": torch.__version__,
        },
        "model": {
            "feature_extractor": "DINO v2 (ViT Base)",
            "classifier": "MLP (768 → 256 → 128 → 2)",
            "input_size": "224×224 pixels",
            "feature_dimension": 768,
        },
        "performance": {
            "feature_extraction_speed": "~5.5 images/sec",
            "classification_speed": "~1000+ images/sec",
            "expected_accuracy": "100% (validated on 583 test images)",
        }
    }

# ============================================================================
# STARTUP
# ============================================================================

@app.on_event("startup")
async def startup_event():
    print("\n" + "="*60)
    print("🚀 FastAPI Server Starting")
    print("="*60)
    print(f"✅ Models loaded and ready")
    print(f"✅ GPU: {torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'}")
    print(f"✅ Web UI at: http://localhost:8000")
    print(f"✅ API Docs at: http://localhost:8000/docs")
    print("="*60 + "\n")

if __name__ == "__main__":
    import uvicorn
    uvicorn.run(app, host="0.0.0.0", port=8000, reload=False)
