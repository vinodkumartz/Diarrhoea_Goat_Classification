"""
🐐 Goat Diarrhoea Detection - Batch Analysis & Statistics
Analyze model performance across multiple images
"""

import json
from pathlib import Path
import matplotlib.pyplot as plt
import numpy as np
from goat_inference import GoatDiarrhoeaInference
import argparse
from tqdm import tqdm

def analyze_batch(image_dir, output_file="batch_analysis.json"):
    """Analyze all images in a directory"""
    
    print("\n" + "="*60)
    print("🔍 BATCH ANALYSIS")
    print("="*60)
    
    # Initialize inference
    inference = GoatDiarrhoeaInference()
    
    # Get all images
    image_paths = list(Path(image_dir).glob("**/*.jpg"))
    image_paths += list(Path(image_dir).glob("**/*.png"))
    image_paths += list(Path(image_dir).glob("**/*.jpeg"))
    
    print(f"\n📁 Found {len(image_paths)} images")
    
    # Make predictions
    results = []
    for img_path in tqdm(image_paths, desc="Processing"):
        result = inference.predict(img_path)
        if result:
            result['image_path'] = str(img_path)
            results.append(result)
    
    # Save results
    with open(output_file, 'w') as f:
        json.dump(results, f, indent=4)
    
    print(f"\n✅ Results saved to {output_file}")
    
    # Statistics
    print("\n" + "="*60)
    print("📊 STATISTICS")
    print("="*60)
    
    healthy_count = sum(1 for r in results if r['prediction'] == 'Healthy')
    diarrhea_count = sum(1 for r in results if r['prediction'] == 'Diarrhoea')
    
    print(f"\n✅ Total images: {len(results)}")
    print(f"✅ Healthy: {healthy_count} ({healthy_count/len(results)*100:.1f}%)")
    print(f"✅ Diarrhoea: {diarrhea_count} ({diarrhea_count/len(results)*100:.1f}%)")
    
    # Confidence statistics
    healthy_probs = [r['healthy_prob'] for r in results]
    diarrhea_probs = [r['diarrhea_prob'] for r in results]
    
    print(f"\n📊 Confidence Statistics:")
    print(f"   Healthy Prediction Confidence: {np.mean(healthy_probs):.4f} ± {np.std(healthy_probs):.4f}")
    print(f"   Diarrhoea Prediction Confidence: {np.mean(diarrhea_probs):.4f} ± {np.std(diarrhea_probs):.4f}")
    
    # Visualization
    fig, axes = plt.subplots(2, 2, figsize=(12, 10))
    
    # Prediction distribution
    categories = ['Healthy', 'Diarrhoea']
    counts = [healthy_count, diarrhea_count]
    colors = ['#2ecc71', '#e74c3c']
    
    axes[0, 0].bar(categories, counts, color=colors)
    axes[0, 0].set_ylabel('Count')
    axes[0, 0].set_title('Prediction Distribution')
    axes[0, 0].grid(axis='y', alpha=0.3)
    
    # Confidence distribution
    axes[0, 1].hist([r['confidence'] for r in results], bins=30, color='#3498db', edgecolor='black')
    axes[0, 1].set_xlabel('Confidence')
    axes[0, 1].set_ylabel('Frequency')
    axes[0, 1].set_title('Model Confidence Distribution')
    axes[0, 1].grid(alpha=0.3)
    
    # Healthy prob distribution
    axes[1, 0].hist(healthy_probs, bins=30, color='#2ecc71', edgecolor='black', alpha=0.7)
    axes[1, 0].set_xlabel('Healthy Probability')
    axes[1, 0].set_ylabel('Frequency')
    axes[1, 0].set_title('Healthy Probability Distribution')
    axes[1, 0].grid(alpha=0.3)
    
    # Diarrhoea prob distribution
    axes[1, 1].hist(diarrhea_probs, bins=30, color='#e74c3c', edgecolor='black', alpha=0.7)
    axes[1, 1].set_xlabel('Diarrhoea Probability')
    axes[1, 1].set_ylabel('Frequency')
    axes[1, 1].set_title('Diarrhoea Probability Distribution')
    axes[1, 1].grid(alpha=0.3)
    
    plt.tight_layout()
    plt.savefig('batch_analysis.png', dpi=150)
    print(f"\n📊 Visualizations saved to batch_analysis.png")
    plt.close()
    
    return results

def compare_predictions(results_file1, results_file2):
    """Compare two sets of predictions"""
    
    with open(results_file1) as f:
        results1 = json.load(f)
    
    with open(results_file2) as f:
        results2 = json.load(f)
    
    print("\n" + "="*60)
    print("📊 COMPARISON")
    print("="*60)
    
    print(f"\nSet 1: {len(results1)} results")
    print(f"Set 2: {len(results2)} results")
    
    if len(results1) != len(results2):
        print("⚠️  Different number of results!")
        return
    
    # Compare predictions
    matches = 0
    for r1, r2 in zip(results1, results2):
        if r1['prediction'] == r2['prediction']:
            matches += 1
    
    print(f"\n✅ Matching predictions: {matches}/{len(results1)} ({matches/len(results1)*100:.1f}%)")
    
    # Confidence comparison
    conf1 = [r['confidence'] for r in results1]
    conf2 = [r['confidence'] for r in results2]
    
    print(f"\nConfidence:")
    print(f"   Set 1: {np.mean(conf1):.4f} ± {np.std(conf1):.4f}")
    print(f"   Set 2: {np.mean(conf2):.4f} ± {np.std(conf2):.4f}")

def main():
    parser = argparse.ArgumentParser(
        description="Batch analysis for goat diarrhoea detection"
    )
    parser.add_argument(
        "--batch", type=str, required=True,
        help="Directory with images to analyze"
    )
    parser.add_argument(
        "--output", type=str, default="batch_analysis.json",
        help="Output file for results"
    )
    parser.add_argument(
        "--compare", type=str, nargs=2,
        help="Compare two result files"
    )
    
    args = parser.parse_args()
    
    if args.compare:
        compare_predictions(args.compare[0], args.compare[1])
    else:
        analyze_batch(args.batch, args.output)

if __name__ == "__main__":
    main()
