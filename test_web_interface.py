"""
Test the web interface serving
"""
import requests

# Test root endpoint
print("="*70)
print("🌐 Testing Web Interface")
print("="*70)

response = requests.get('http://localhost:8000/')
if response.status_code == 200:
    if '<!DOCTYPE html>' in response.text:
        print("✅ HTML interface is being served at http://localhost:8000/")
        print(f"   Response size: {len(response.text):,} bytes")
        print(f"   ✓ Has DOCTYPE")
        print(f"   ✓ Contains 'Goat Diarrhoea Detection': {'Goat Diarrhoea Detection' in response.text}")
        print(f"   ✓ Contains form for upload: {'UploadFile' in response.text or 'upload' in response.text.lower()}")
        print(f"   ✓ Contains /api/predict endpoint reference: {'/api/predict' in response.text}")
        print(f"\n🎉 Web interface is ready for use!")
        print(f"\n   Open your browser and go to:")
        print(f"   👉 http://localhost:8000")
    else:
        print("❌ Root endpoint is not returning HTML")
        print(f"Response preview:\n{response.text[:1000]}")
else:
    print(f"❌ Error connecting to root endpoint: {response.status_code}")
    print(response.text)

print("="*70)
