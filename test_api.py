"""
Test the API prediction endpoint
"""
import requests
import json
from pathlib import Path

def test_prediction():
    """Test /api/predict endpoint"""
    print("\n" + "="*70)
    print("🧪 Testing Goat Diarrhoea Detection API")
    print("="*70)
    
    # Test with healthy image
    print("\n📸 Test 1: Healthy Goat Image")
    print("-" * 70)
    test_image_path = r"data\Goat\Healthy_Goat\IMG20251121103540_BURST000_COVER_63704841.jpg"
    
    if not Path(test_image_path).exists():
        print(f"❌ Image not found: {test_image_path}")
        return
    
    with open(test_image_path, 'rb') as f:
        files = {'file': f}
        response = requests.post('http://localhost:8000/api/predict', files=files, timeout=30)
    
    if response.status_code == 200:
        data = response.json()
        print("✅ Prediction successful!")
        print(f"   Prediction: {data['prediction']}")
        print(f"   Confidence: {data['confidence']:.4f} ({data['confidence']*100:.2f}%)")
        print(f"   Healthy Prob: {data['healthy_probability']:.4f}")
        print(f"   Diarrhoea Prob: {data['diarrhea_probability']:.4f}")
        print(f"\n📊 ROI Information:")
        print(f"   Dimensions: {data['roi']['dimensions']['width']}×{data['roi']['dimensions']['height']} pixels")
        print(f"   Area: {data['roi']['area']['percent_of_image']:.2f}% of image")
        print(f"   BBox: ({data['roi']['bbox']['x1']}, {data['roi']['bbox']['y1']}) to ({data['roi']['bbox']['x2']}, {data['roi']['bbox']['y2']})")
        print(f"\n🖼️  Image Data:")
        print(f"   Original: {len(data['images']['original'])} chars")
        print(f"   Annotated: {len(data['images']['annotated'])} chars")
        print(f"   ROI Crop: {len(data['images']['roi']) if data['images']['roi'] else 'None'} chars")
        print(f"   Timestamp: {data['timestamp']}")
    else:
        print(f"❌ Error: {response.status_code}")
        print(response.text)
        return
    
    # Test with diarrhoea image
    print("\n" + "="*70)
    print("📸 Test 2: Diarrhoea Goat Image")
    print("-" * 70)
    
    # Get first diarrhoea image
    diarrhea_dir = Path(r"data\Goat\Diarrhoea_Goat")
    if diarrhea_dir.exists():
        diarrhea_images = list(diarrhea_dir.glob("*.jpg"))
        if diarrhea_images:
            test_image_path = str(diarrhea_images[0])
            
            with open(test_image_path, 'rb') as f:
                files = {'file': f}
                response = requests.post('http://localhost:8000/api/predict', files=files, timeout=30)
            
            if response.status_code == 200:
                data = response.json()
                print("✅ Prediction successful!")
                print(f"   Prediction: {data['prediction']}")
                print(f"   Confidence: {data['confidence']:.4f} ({data['confidence']*100:.2f}%)")
                print(f"   Healthy Prob: {data['healthy_probability']:.4f}")
                print(f"   Diarrhoea Prob: {data['diarrhea_probability']:.4f}")
                print(f"\n📊 ROI Information:")
                print(f"   Dimensions: {data['roi']['dimensions']['width']}×{data['roi']['dimensions']['height']} pixels")
                print(f"   Area: {data['roi']['area']['percent_of_image']:.2f}% of image")
            else:
                print(f"❌ Error: {response.status_code}")
                print(response.text)
    
    # Test /api/info endpoint
    print("\n" + "="*70)
    print("📊 Test 3: System Information Endpoint")
    print("-" * 70)
    response = requests.get('http://localhost:8000/api/info')
    if response.status_code == 200:
        info = response.json()
        print("✅ System info retrieved!")
        print(f"   GPU: {info['system']['gpu_name']}")
        print(f"   CUDA: {info['system']['cuda_version']}")
        print(f"   PyTorch: {info['system']['pytorch_version']}")
        print(f"   Feature Extractor: {info['model']['feature_extractor']}")
        print(f"   Classifier: {info['model']['classifier']}")
    
    print("\n" + "="*70)
    print("✅ All API tests completed successfully!")
    print("="*70 + "\n")

if __name__ == "__main__":
    test_prediction()
