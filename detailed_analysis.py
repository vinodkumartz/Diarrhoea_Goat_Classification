"""
🐐 Goat Diarrhoea Detection - ROI Visualization & Detailed Analysis
Detect region of interest (anus area), visualize with boundaries, and create detailed reports
"""

import torch
import torch.nn as nn
import timm
from torchvision import transforms
from PIL import Image, ImageDraw
import numpy as np
import cv2
from pathlib import Path
import json
from tqdm import tqdm
import pandas as pd
from datetime import datetime
import matplotlib.pyplot as plt
import matplotlib.patches as patches
from goat_inference import GoatDiarrhoeaInference, MLPClassifier, InferenceConfig

# ============================================================================
# ROI DETECTION & VISUALIZATION
# ============================================================================

class ROIDetector:
    """Detect region of interest (anus area) in goat image"""
    
    def __init__(self):
        self.expansion_ratio = 1.2
    
    def detect_roi(self, image_path):
        """Detect ROI (anus area) using edge detection"""
        try:
            img = cv2.imread(str(image_path))
            if img is None:
                return None, (0, 0, img.shape[1], img.shape[0]) if img is not None else None
            
            original_h, original_w = img.shape[:2]
            
            # Convert to grayscale
            gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
            
            # Apply edge detection
            edges = cv2.Canny(gray, 50, 150)
            
            # Find contours
            contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
            
            if not contours:
                # Default to center region
                return img, (original_w//4, original_h//4, 3*original_w//4, 3*original_h//4)
            
            # Find largest contour (the goat)
            largest_contour = max(contours, key=cv2.contourArea)
            x, y, w, h = cv2.boundingRect(largest_contour)
            
            # Focus on bottom region (anus area)
            center_x = x + w // 2
            center_y = y + h  # Bottom of goat
            
            roi_w = int(w * self.expansion_ratio)
            roi_h = int(h * self.expansion_ratio * 0.4)
            
            x1 = max(0, center_x - roi_w // 2)
            y1 = max(0, center_y - roi_h)
            x2 = min(original_w, x1 + roi_w)
            y2 = min(original_h, y1 + roi_h)
            
            # Ensure non-zero dimensions
            if x2 <= x1 or y2 <= y1:
                x1, y1, x2, y2 = 0, 0, original_w, original_h
            
            roi_img = img[y1:y2, x1:x2]
            
            return roi_img, (x1, y1, x2, y2)
            
        except Exception as e:
            print(f"Error detecting ROI: {e}")
            return None, None
    
    def visualize_with_boundary(self, image_path, bbox, prediction, confidence):
        """Create visualization with ROI boundary"""
        try:
            img = cv2.imread(str(image_path))
            if img is None:
                return None
            
            x1, y1, x2, y2 = bbox
            
            # Draw rectangle
            color = (0, 255, 0) if prediction == "Healthy" else (0, 0, 255)  # Green=Healthy, Red=Disease
            thickness = 3
            cv2.rectangle(img, (x1, y1), (x2, y2), color, thickness)
            
            # Add text label
            text = f"{prediction} ({confidence:.2%})"
            font = cv2.FONT_HERSHEY_SIMPLEX
            font_scale = 0.7
            font_thickness = 2
            
            text_size = cv2.getTextSize(text, font, font_scale, font_thickness)[0]
            text_x = x1
            text_y = max(y1 - 10, 30)
            
            # Background rectangle for text
            cv2.rectangle(img, 
                         (text_x - 5, text_y - text_size[1] - 5),
                         (text_x + text_size[0] + 5, text_y + 5),
                         color, -1)
            
            # Text
            cv2.putText(img, text, (text_x, text_y),
                       font, font_scale, (255, 255, 255), font_thickness)
            
            return img
            
        except Exception as e:
            print(f"Error visualizing: {e}")
            return None

# ============================================================================
# DETAILED ANALYSIS & REPORTING
# ============================================================================

class DetailedAnalyzer:
    """Perform detailed analysis with ROI visualization"""
    
    def __init__(self, model_path=None):
        self.inference = GoatDiarrhoeaInference(model_path=model_path)
        self.roi_detector = ROIDetector()
    
    def analyze_image(self, image_path):
        """Detailed analysis of single image"""
        
        # ROI detection
        roi_img, bbox = self.roi_detector.detect_roi(image_path)
        
        # Get prediction
        result = self.inference.predict(image_path)
        
        if result is None or bbox is None:
            return None
        
        # Visualize
        vis_img = self.roi_detector.visualize_with_boundary(
            image_path,
            bbox,
            result['prediction'],
            result['confidence']
        )
        
        # Calculate ROI dimensions
        x1, y1, x2, y2 = bbox
        roi_width = x2 - x1
        roi_height = y2 - y1
        roi_area = roi_width * roi_height
        
        # Calculate original image dimensions
        orig_img = cv2.imread(str(image_path))
        orig_h, orig_w = orig_img.shape[:2]
        orig_area = orig_w * orig_h
        
        analysis = {
            'image_path': str(image_path),
            'image_name': Path(image_path).name,
            'prediction': result['prediction'],
            'confidence': result['confidence'],
            'healthy_prob': result['healthy_prob'],
            'diarrhea_prob': result['diarrhea_prob'],
            
            # ROI measurements
            'roi_x1': int(x1),
            'roi_y1': int(y1),
            'roi_x2': int(x2),
            'roi_y2': int(y2),
            'roi_width': int(roi_width),
            'roi_height': int(roi_height),
            'roi_area': int(roi_area),
            'roi_area_percent': float(roi_area / orig_area * 100),
            
            # Image dimensions
            'image_width': orig_w,
            'image_height': orig_h,
            'image_area': orig_area,
            
            # Visualization
            'visualization': vis_img,
            'roi_image': roi_img,
        }
        
        return analysis
    
    def analyze_batch(self, image_dir, num_samples=20):
        """Analyze batch of images"""
        
        image_paths = list(Path(image_dir).glob("**/*.jpg"))
        image_paths += list(Path(image_dir).glob("**/*.png"))
        image_paths += list(Path(image_dir).glob("**/*.jpeg"))
        
        # Sample if too many
        if len(image_paths) > num_samples:
            import random
            image_paths = random.sample(image_paths, num_samples)
        
        results = []
        visualizations = []
        
        for img_path in tqdm(image_paths, desc="Analyzing images"):
            analysis = self.analyze_image(img_path)
            if analysis:
                results.append(analysis)
                visualizations.append({
                    'name': analysis['image_name'],
                    'vis_img': analysis['visualization'],
                    'roi_img': analysis['roi_image'],
                    'prediction': analysis['prediction'],
                    'confidence': analysis['confidence']
                })
        
        return results, visualizations

# ============================================================================
# EXCEL REPORTING
# ============================================================================

def create_excel_report(results, output_file="detailed_analysis_report.xlsx"):
    """Create detailed Excel report with all measurements"""
    
    # Prepare data for Excel
    data = []
    for r in results:
        data.append({
            'Image Name': r['image_name'],
            'Prediction': r['prediction'],
            'Confidence (%)': round(r['confidence'] * 100, 2),
            'Healthy Probability (%)': round(r['healthy_prob'] * 100, 2),
            'Diarrhoea Probability (%)': round(r['diarrhea_prob'] * 100, 2),
            'ROI X1 (pixels)': r['roi_x1'],
            'ROI Y1 (pixels)': r['roi_y1'],
            'ROI X2 (pixels)': r['roi_x2'],
            'ROI Y2 (pixels)': r['roi_y2'],
            'ROI Width (pixels)': r['roi_width'],
            'ROI Height (pixels)': r['roi_height'],
            'ROI Area (pixels²)': r['roi_area'],
            'ROI Area (%)': round(r['roi_area_percent'], 2),
            'Image Width (pixels)': r['image_width'],
            'Image Height (pixels)': r['image_height'],
            'Image Area (pixels²)': r['image_area'],
        })
    
    df = pd.DataFrame(data)
    
    # Create Excel writer
    with pd.ExcelWriter(output_file, engine='openpyxl') as writer:
        df.to_excel(writer, sheet_name='Detailed Results', index=False)
        
        # Summary statistics
        summary_data = {
            'Metric': [
                'Total Images Analyzed',
                'Healthy Predictions',
                'Diarrhoea Predictions',
                'Overall Confidence (Avg)',
                'Overall Confidence (Min)',
                'Overall Confidence (Max)',
                'Avg ROI Width (pixels)',
                'Avg ROI Height (pixels)',
                'Avg ROI Area (% of image)',
            ],
            'Value': [
                len(results),
                len([r for r in results if r['prediction'] == 'Healthy']),
                len([r for r in results if r['prediction'] == 'Diarrhoea']),
                round(np.mean([r['confidence'] for r in results]) * 100, 2),
                round(np.min([r['confidence'] for r in results]) * 100, 2),
                round(np.max([r['confidence'] for r in results]) * 100, 2),
                round(np.mean([r['roi_width'] for r in results]), 0),
                round(np.mean([r['roi_height'] for r in results]), 0),
                round(np.mean([r['roi_area_percent'] for r in results]), 2),
            ]
        }
        
        summary_df = pd.DataFrame(summary_data)
        summary_df.to_excel(writer, sheet_name='Summary', index=False)
    
    print(f"\n✅ Excel report saved: {output_file}")
    return df

# ============================================================================
# VISUALIZATION & REPORT GENERATION
# ============================================================================

def save_visualization_grid(visualizations, output_dir="roi_visualizations"):
    """Save grid of visualized images"""
    
    Path(output_dir).mkdir(exist_ok=True)
    
    # Save individual visualizations
    for i, vis in enumerate(visualizations):
        output_path = Path(output_dir) / f"{i+1:02d}_{vis['name']}"
        output_path = output_path.with_suffix('.jpg')
        cv2.imwrite(str(output_path), vis['vis_img'])
    
    print(f"\n✅ Visualizations saved to {output_dir}/")

def create_summary_report(results):
    """Create text summary report"""
    
    healthy_count = len([r for r in results if r['prediction'] == 'Healthy'])
    diarrhea_count = len([r for r in results if r['prediction'] == 'Diarrhoea'])
    
    report = f"""
╔{'='*70}╗
║{'DETAILED ANALYSIS REPORT - ROI DETECTION AND CLASSIFICATION':^70}║
╚{'='*70}╝

Generated: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}

{'='*70}
📊 SUMMARY STATISTICS
{'='*70}

Total Images Analyzed: {len(results)}
  ├─ Healthy Predictions: {healthy_count} ({healthy_count/len(results)*100:.1f}%)
  └─ Diarrhoea Predictions: {diarrhea_count} ({diarrhea_count/len(results)*100:.1f}%)

Confidence Metrics:
  ├─ Average Confidence: {np.mean([r['confidence'] for r in results]):.4f}
  ├─ Min Confidence: {np.min([r['confidence'] for r in results]):.4f}
  ├─ Max Confidence: {np.max([r['confidence'] for r in results]):.4f}
  └─ Std Deviation: {np.std([r['confidence'] for r in results]):.4f}

ROI Measurements (Average):
  ├─ ROI Width: {np.mean([r['roi_width'] for r in results]):.0f} pixels
  ├─ ROI Height: {np.mean([r['roi_height'] for r in results]):.0f} pixels
  ├─ ROI Area: {np.mean([r['roi_area'] for r in results]):.0f} pixels²
  └─ ROI as % of Image: {np.mean([r['roi_area_percent'] for r in results]):.2f}%

{'='*70}
📋 DETAILED RESULTS (First 10 Images)
{'='*70}
"""
    
    for i, result in enumerate(results[:10]):
        report += f"""
Image {i+1}: {result['image_name']}
  Prediction: {result['prediction']} (Confidence: {result['confidence']:.4f})
  Probabilities: Healthy={result['healthy_prob']:.4f}, Diarrhoea={result['diarrhea_prob']:.4f}
  ROI Bbox: ({result['roi_x1']}, {result['roi_y1']}) → ({result['roi_x2']}, {result['roi_y2']})
  ROI Dimensions: {result['roi_width']}×{result['roi_height']} pixels
  ROI Area: {result['roi_area']} pixels² ({result['roi_area_percent']:.2f}% of image)
"""
    
    return report

# ============================================================================
# MAIN
# ============================================================================

def main():
    print("\n" + "="*70)
    print("🔍 DETAILED ROI ANALYSIS WITH VISUALIZATION")
    print("="*70)
    
    # Initialize analyzer
    analyzer = DetailedAnalyzer()
    
    # Analyze test images
    test_dir = Path("data/Goat")
    
    print(f"\n📊 Analyzing images from {test_dir}...")
    results, visualizations = analyzer.analyze_batch(test_dir, num_samples=20)
    
    print(f"\n✅ Analyzed {len(results)} images")
    
    # Save visualizations
    save_visualization_grid(visualizations, output_dir="roi_visualizations")
    
    # Create Excel report
    create_excel_report(results, output_file="detailed_analysis_report.xlsx")
    
    # Create text report
    report = create_summary_report(results)
    print(report)
    
    # Save text report
    with open("analysis_summary.txt", 'w', encoding='utf-8') as f:
        f.write(report)
    
    print(f"\n✅ Text report saved: analysis_summary.txt")
    
    # Save JSON for integration
    json_results = []
    for r in results:
        r_copy = r.copy()
        r_copy.pop('visualization', None)
        r_copy.pop('roi_image', None)
        json_results.append(r_copy)
    
    with open("analysis_results.json", 'w') as f:
        json.dump(json_results, f, indent=4)
    
    print(f"✅ JSON results saved: analysis_results.json")
    
    return results, visualizations

if __name__ == "__main__":
    results, visualizations = main()
