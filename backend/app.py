"""
Flask Backend untuk Melanoma Classification
Model: Exp3C - Fine-Tuned InceptionV3 dengan Color Constancy
Accuracy: 89.5%
"""

from flask import Flask, request, jsonify
from flask_cors import CORS
import numpy as np
import cv2
import os
from pathlib import Path
import tensorflow as tf
from tensorflow.keras.models import load_model

app = Flask(__name__)
CORS(app)  # Enable CORS untuk komunikasi dengan frontend

# ============================================================================
# CONFIGURATION
# ============================================================================

# Path ke model terbaik
BASE_DIR = Path(r"c:\Users\rafel\Desktop\SEM 5\Advance Machine Learning\MODEL DATA SCIENCE\UAS")
MODEL_PATH = BASE_DIR / "model" / "Exp3C_Model3_FineTuned_TrainPrep_TestPrep.h5"

# Model parameters
IMG_SIZE = (224, 224)
THRESHOLD = 0.5  # Threshold untuk klasifikasi

# Load model saat startup
print("Loading model...")
try:
    model = load_model(MODEL_PATH)
    print(f"✅ Model loaded successfully from: {MODEL_PATH}")
    print(f"   Model input shape: {model.input_shape}")
    print(f"   Model output shape: {model.output_shape}")
except Exception as e:
    print(f"❌ Error loading model: {e}")
    model = None

# ============================================================================
# PREPROCESSING FUNCTIONS (Same as training)
# ============================================================================

def hair_removal(image):
    """
    Remove hair from skin lesion image using blackhat morphology.
    
    Args:
        image: RGB image (numpy array)
    
    Returns:
        RGB image with hair removed
    """
    # Convert to grayscale
    gray = cv2.cvtColor(image, cv2.COLOR_RGB2GRAY)
    
    # Blackhat morphology
    kernel = cv2.getStructuringElement(cv2.MORPH_RECT, (17, 17))
    blackhat = cv2.morphologyEx(gray, cv2.MORPH_BLACKHAT, kernel)
    
    # Threshold to create mask
    _, mask = cv2.threshold(blackhat, 10, 255, cv2.THRESH_BINARY)
    
    # Inpainting
    bgr_image = cv2.cvtColor(image, cv2.COLOR_RGB2BGR)
    result = cv2.inpaint(bgr_image, mask, 3, cv2.INPAINT_TELEA)
    
    # Convert back to RGB
    result_rgb = cv2.cvtColor(result, cv2.COLOR_BGR2RGB)
    return result_rgb


def shades_of_gray_constancy(image, power=6, sigma=3):
    """
    Apply Shades of Gray color constancy algorithm.
    
    Args:
        image: RGB image (numpy array, uint8)
        power: Minkowski norm parameter (higher = closer to max)
        sigma: Standard deviation for Gaussian blur
    
    Returns:
        Color-corrected RGB image
    """
    # Convert to float
    img_float = image.astype(np.float64)
    
    # Apply Gaussian blur
    img_blurred = cv2.GaussianBlur(img_float, (0, 0), sigma)
    
    # Compute Minkowski norm for each channel
    norm_channels = []
    for c in range(3):
        channel = img_blurred[:, :, c]
        norm = np.power(np.mean(np.power(channel + 1e-6, power)), 1/power)
        norm_channels.append(norm)
    
    # Calculate illuminant estimate
    illuminant = np.array(norm_channels)
    
    # Normalize by illuminant
    corrected = np.zeros_like(img_float)
    for c in range(3):
        corrected[:, :, c] = img_float[:, :, c] / (illuminant[c] + 1e-6)
    
    # Scale to [0, 255]
    corrected = np.clip(corrected, 0, 255)
    
    return corrected.astype(np.uint8)


def preprocess_image(image):
    """
    Full preprocessing pipeline for Exp3C model.
    
    Steps:
    1. Hair Removal
    2. Color Constancy (Shades of Gray)
    3. Resize to 224x224
    4. Normalize to [0, 1]
    
    Args:
        image: RGB image (numpy array, uint8)
    
    Returns:
        Preprocessed image ready for model input (1, 224, 224, 3)
    """
    # Step 1: Hair Removal
    img = hair_removal(image)
    
    # Step 2: Color Constancy
    img = shades_of_gray_constancy(img)
    
    # Step 3: Resize
    img = cv2.resize(img, IMG_SIZE)
    
    # Step 4: Normalize
    img = img.astype(np.float32) / 255.0
    
    # Add batch dimension
    img = np.expand_dims(img, axis=0)
    
    return img


# ============================================================================
# API ENDPOINTS
# ============================================================================

@app.route('/health', methods=['GET'])
def health_check():
    """Health check endpoint."""
    return jsonify({
        'status': 'healthy',
        'model_loaded': model is not None,
        'model_path': str(MODEL_PATH)
    })


@app.route('/predict', methods=['POST'])
def predict():
    """
    Predict melanoma from uploaded image.
    
    Request:
        - file: Image file (multipart/form-data)
    
    Response:
        JSON with prediction results
    """
    try:
        # Check if model is loaded
        if model is None:
            return jsonify({
                'error': 'Model not loaded',
                'message': 'Terjadi kesalahan pada server. Model belum dimuat.'
            }), 500
        
        # Check if file is provided
        if 'file' not in request.files:
            return jsonify({
                'error': 'No file provided',
                'message': 'Tidak ada file yang diunggah. Silakan pilih gambar lesi kulit.'
            }), 400
        
        file = request.files['file']
        
        # Check if file is empty
        if file.filename == '':
            return jsonify({
                'error': 'Empty filename',
                'message': 'File yang diunggah kosong. Silakan pilih gambar yang valid.'
            }), 400
        
        # Read image
        file_bytes = np.frombuffer(file.read(), np.uint8)
        image = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)
        
        if image is None:
            return jsonify({
                'error': 'Invalid image',
                'message': 'Gambar tidak valid atau tidak dapat dibaca. Pastikan file adalah gambar yang valid (JPG, PNG, dll).'
            }), 400
        
        # Convert BGR to RGB
        image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        
        # Preprocess image
        preprocessed = preprocess_image(image)
        
        # Predict
        prediction = model.predict(preprocessed, verbose=0)[0][0]
        prediction = float(prediction)  # Convert to Python float
        
        # Determine result
        is_melanoma = prediction >= THRESHOLD
        result_class = "Melanoma" if is_melanoma else "Non-Melanoma"
        
        # Calculate confidence
        confidence = prediction if is_melanoma else (1 - prediction)
        confidence_percent = round(confidence * 100, 1)
        
        # Interpret confidence level
        if confidence >= 0.7:
            interpretation = "Tingkat kepercayaan tinggi"
        elif confidence >= 0.5:
            interpretation = "Tingkat kepercayaan sedang"
        else:
            interpretation = "Tingkat kepercayaan rendah - gambar mungkin kurang jelas"
        
        # Warning if confidence is too low
        warning = None
        if 0.45 <= confidence <= 0.55:
            warning = ("Model tidak yakin dengan hasil ini. Gambar mungkin kurang jelas atau fokus. "
                      "Coba unggah gambar dengan pencahayaan dan fokus yang lebih baik.")
        
        # Return response
        return jsonify({
            'success': True,
            'result': result_class,
            'is_melanoma': is_melanoma,
            'raw_prediction': prediction,
            'confidence': confidence,
            'confidence_percent': confidence_percent,
            'interpretation': interpretation,
            'warning': warning,
            'threshold': THRESHOLD,
            'model_name': 'Exp3C - Fine-Tuned InceptionV3',
            'model_metrics': {
                'accuracy': 89.5,
                'precision': 90.4,
                'recall': 88.3,
                'f1_score': 89.4
            }
        })
    
    except Exception as e:
        print(f"Error during prediction: {e}")
        return jsonify({
            'error': 'Prediction failed',
            'message': f'Terjadi kesalahan saat memproses gambar: {str(e)}'
        }), 500


@app.route('/model-info', methods=['GET'])
def model_info():
    """Get model information."""
    return jsonify({
        'model_name': 'Exp3C - Fine-Tuned InceptionV3',
        'architecture': 'InceptionV3 (pre-trained) + Custom top layers',
        'preprocessing': [
            'Hair Removal (Blackhat morphology + Inpainting)',
            'Color Constancy (Shades of Gray)',
            'Resize to 224x224',
            'Normalization to [0, 1]'
        ],
        'training_data': {
            'total_images': 3000,
            'train_images': 2400,
            'test_images': 600,
            'melanoma': 1500,
            'non_melanoma': 1500
        },
        'metrics': {
            'accuracy': 89.5,
            'precision': 90.4,
            'recall': 88.3,
            'f1_score': 89.4,
            'auc': 95.1
        },
        'confusion_matrix': {
            'true_negative': 267,
            'false_positive': 33,
            'false_negative': 35,
            'true_positive': 265,
            'total_test_cases': 600
        }
    })


# ============================================================================
# MAIN
# ============================================================================

if __name__ == '__main__':
    print("\n" + "="*80)
    print("🚀 MELANOMA CLASSIFICATION BACKEND")
    print("="*80)
    print(f"Model: Exp3C - Fine-Tuned InceptionV3")
    print(f"Accuracy: 89.5%")
    print(f"Port: 5000")
    print(f"Endpoints:")
    print(f"  - GET  /health      : Health check")
    print(f"  - POST /predict     : Predict melanoma from image")
    print(f"  - GET  /model-info  : Get model information")
    print("="*80)
    print("\n⚠️  CORS enabled - frontend dapat mengakses API dari origin lain")
    print("\n✅ Server ready! Waiting for requests...\n")
    
    # Run Flask app
    app.run(debug=True, host='0.0.0.0', port=5000)
