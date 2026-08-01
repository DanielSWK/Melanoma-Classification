"""
Script untuk test prediksi model dengan gambar dari dataset
Untuk validasi apakah model bekerja dengan benar
"""

import os
import sys
import numpy as np
import cv2
import tensorflow as tf
from tensorflow.keras.models import load_model
from pathlib import Path

# ============================================================================
# CONFIGURATION
# ============================================================================

BASE_DIR = Path(r"c:\Users\rafel\Desktop\SEM 5\Advance Machine Learning\MODEL DATA SCIENCE\UAS")
MODEL_PATH = BASE_DIR / "model" / "Exp3C_Model3_FineTuned_TrainPrep_TestPrep.h5"
DATASET_WITH_CC = BASE_DIR / "dataset_with_cc"

IMG_SIZE = (224, 224)
THRESHOLD = 0.5

# ============================================================================
# PREPROCESSING FUNCTIONS
# ============================================================================

def hair_removal(image):
    """Remove hair from skin lesion image"""
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (17, 17))
    blackhat = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, kernel)
    _, mask = cv2.threshold(blackhat, 10, 255, cv2.THRESH_BINARY)
    bgr_image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    result = cv2.inpaint(bgr_image, mask, 3, cv2.INPAINT_TELEA)
    result_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
    return result_rgb

def shades_of_gray_constancy(image, power=6, sigma=3):
    """Apply Shades of Gray color constancy"""
    img_float = image.astype(np.float64)
    img_blurred = cv2.GaussianBlur(img_float, (0, 0), sigma)
    
    norm_channels = []
    for c in range(3):
        channel = img_blurred[:, :, c]
        norm = np.power(np.mean(np.power(channel + 1e-6, power)), 1/power)
        norm_channels.append(norm)
    
    illuminant = np.array(norm_channels)
    corrected = np.zeros_like(img_float)
    for c in range(3):
        corrected[:, :, c] = img_float[:, :, c] / (illuminant[c] + 1e-6)
    
    corrected = np.clip(corrected, 0, 255)
    return corrected.astype(np.uint8)

def preprocess_image(image):
    """Full preprocessing pipeline"""
    img = hair_removal(image)
    img = shades_of_gray_constancy(img)
    img = cv2.resize(img, IMG_SIZE)
    img = img.astype(np.float32) / 255.0
    img = np.expand_dims(img, axis=0)
    return img

# ============================================================================
# MAIN TEST
# ============================================================================

print("="*80)
print("MODEL VALIDATION TEST")
print("="*80)

# Load model
print("\n1. Loading model...")
model = load_model(MODEL_PATH)
print(f"   ✅ Model loaded: {MODEL_PATH.name}")

# Get test images from dataset
print("\n2. Loading test images from dataset...")
melanoma_dir = DATASET_WITH_CC / "Melanoma"
not_melanoma_dir = DATASET_WITH_CC / "NotMelanoma"

melanoma_files = list(melanoma_dir.glob("*.jpg"))[:10]  # First 10
not_melanoma_files = list(not_melanoma_dir.glob("*.jpg"))[:10]  # First 10

print(f"   Selected 10 Melanoma images")
print(f"   Selected 10 NotMelanoma images")

# Test predictions
print("\n3. Testing predictions...")
print("="*80)

# Test Melanoma images
print("\n[MELANOMA IMAGES - Should predict: MELANOMA]")
print("-"*80)
melanoma_correct = 0
melanoma_predictions = []

for i, img_path in enumerate(melanoma_files, 1):
    # Load image (already preprocessed in dataset)
    img = cv2.imread(str(img_path))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, IMG_SIZE)
    img = img.astype(np.float32) / 255.0
    img_input = np.expand_dims(img, axis=0)
    
    # Predict
    prediction = model.predict(img_input, verbose=0)[0][0]
    is_melanoma = prediction >= THRESHOLD
    confidence = prediction if is_melanoma else (1 - prediction)
    
    result = "✅ CORRECT" if is_melanoma else "❌ WRONG"
    melanoma_correct += 1 if is_melanoma else 0
    melanoma_predictions.append(prediction)
    
    print(f"   {i}. {img_path.name[:30]:30} | Pred: {'Melanoma' if is_melanoma else 'Not Melanoma':15} | "
          f"Conf: {confidence*100:5.1f}% | {result}")

melanoma_accuracy = (melanoma_correct / len(melanoma_files)) * 100
print(f"\nMelanoma Accuracy: {melanoma_correct}/{len(melanoma_files)} = {melanoma_accuracy:.1f}%")

# Test Non-Melanoma images
print("\n[NON-MELANOMA IMAGES - Should predict: NOT MELANOMA]")
print("-"*80)
not_melanoma_correct = 0
not_melanoma_predictions = []

for i, img_path in enumerate(not_melanoma_files, 1):
    # Load image (already preprocessed in dataset)
    img = cv2.imread(str(img_path))
    img = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)
    img = cv2.resize(img, IMG_SIZE)
    img = img.astype(np.float32) / 255.0
    img_input = np.expand_dims(img, axis=0)
    
    # Predict
    prediction = model.predict(img_input, verbose=0)[0][0]
    is_melanoma = prediction >= THRESHOLD
    confidence = prediction if is_melanoma else (1 - prediction)
    
    result = "✅ CORRECT" if not is_melanoma else "❌ WRONG"
    not_melanoma_correct += 1 if not is_melanoma else 0
    not_melanoma_predictions.append(prediction)
    
    print(f"   {i}. {img_path.name[:30]:30} | Pred: {'Melanoma' if is_melanoma else 'Not Melanoma':15} | "
          f"Conf: {confidence*100:5.1f}% | {result}")

not_melanoma_accuracy = (not_melanoma_correct / len(not_melanoma_files)) * 100
print(f"\nNot Melanoma Accuracy: {not_melanoma_correct}/{len(not_melanoma_files)} = {not_melanoma_accuracy:.1f}%")

# Summary
print("\n" + "="*80)
print("SUMMARY")
print("="*80)
print(f"Melanoma Images:     {melanoma_correct}/{len(melanoma_files)} correct ({melanoma_accuracy:.1f}%)")
print(f"Not Melanoma Images: {not_melanoma_correct}/{len(not_melanoma_files)} correct ({not_melanoma_accuracy:.1f}%)")
print(f"Overall Accuracy:    {(melanoma_correct + not_melanoma_correct)}/{len(melanoma_files) + len(not_melanoma_files)} "
      f"({((melanoma_correct + not_melanoma_correct) / (len(melanoma_files) + len(not_melanoma_files))) * 100:.1f}%)")

# Prediction distribution
print(f"\n[PREDICTION DISTRIBUTION]")
print(f"Melanoma predictions range:     {min(melanoma_predictions):.3f} - {max(melanoma_predictions):.3f}")
print(f"Not Melanoma predictions range: {min(not_melanoma_predictions):.3f} - {max(not_melanoma_predictions):.3f}")

# Check if any Not Melanoma images are near threshold
near_threshold = [p for p in not_melanoma_predictions if 0.4 < p < 0.6]
if near_threshold:
    print(f"\n⚠️  WARNING: {len(near_threshold)} Not Melanoma images have predictions near threshold (0.4-0.6)")
    print(f"   This indicates model uncertainty for these images.")

print("\n" + "="*80)
print("CONCLUSION:")
if melanoma_accuracy >= 85 and not_melanoma_accuracy >= 85:
    print("✅ Model is working correctly. False positives are normal given 89.5% accuracy.")
elif not_melanoma_accuracy < 80:
    print("⚠️  Model has high false positive rate on Not Melanoma images.")
    print("   Possible causes:")
    print("   1. Images have melanoma-like characteristics")
    print("   2. Preprocessing issues")
    print("   3. Model bias toward detecting melanoma (high recall)")
else:
    print("⚠️  Mixed results. Review individual predictions above.")
print("="*80)
