# Melanoma Classification Web Application

A web-based application for automated melanoma classification using a fine-tuned **InceptionV3** deep learning model (Exp3C). The application provides image classification, prediction confidence, model performance metrics, and an intuitive interface for demonstrating AI-assisted skin lesion analysis.

> **Disclaimer**
> This application is intended for research and educational purposes only. It is **not** a medical diagnostic tool and should not replace professional clinical evaluation.

---

## Overview

This project integrates a deep learning model with a web interface, allowing users to upload dermoscopic skin lesion images and receive an automated prediction indicating whether the lesion is classified as **Melanoma** or **Non-Melanoma**.

The backend is implemented using **Flask**, while the frontend is built with **HTML, CSS, and JavaScript**.

---

## Model Performance

| Metric    |     Score |
| --------- | --------: |
| Accuracy  | **89.5%** |
| Precision | **90.4%** |
| Recall    | **88.3%** |
| F1-Score  | **89.4%** |
| AUC       | **95.1%** |

**Model:** Exp3C – Fine-Tuned InceptionV3

---

## Features

* Skin lesion classification (Melanoma / Non-Melanoma)
* Prediction confidence score
* Interactive visualization of model performance
* Confusion matrix summary
* AI explanation ("Moment of Insight")
* Image validation and error handling
* REST API for prediction requests

---

## Project Structure

```text
Melanoma-Classification/
│
├── index.html              # Frontend interface
├── style.css               # User interface styling
├── script.js               # Frontend logic
│
├── backend/
│   ├── app.py              # Flask application
│   └── requirements.txt    # Python dependencies
│
└── README.md
```

---

## Installation

### 1. Clone the repository

```bash
git clone https://github.com/your-username/Melanoma-Classification.git
cd Melanoma-Classification
```

### 2. Install backend dependencies

```bash
cd backend
pip install -r requirements.txt
```

If GPU acceleration is unavailable, TensorFlow CPU can be used instead.

```bash
pip uninstall tensorflow
pip install tensorflow-cpu==2.12.0
```

### 3. Start the backend server

```bash
python app.py
```

The API will be available at:

```text
http://localhost:5000
```

### 4. Run the frontend

You can open the application using one of the following methods:

* Open `index.html` directly in a browser.
* Use the **Live Server** extension in Visual Studio Code.
* Serve the project with Python:

```bash
python -m http.server 8000
```

Then visit:

```text
http://localhost:8000
```

---

## API Endpoints

| Method | Endpoint      | Description                                        |
| ------ | ------------- | -------------------------------------------------- |
| GET    | `/health`     | Server health check                                |
| POST   | `/predict`    | Predict melanoma from an uploaded image            |
| GET    | `/model-info` | Retrieve model information and performance metrics |

### Prediction Request

```http
POST /predict
Content-Type: multipart/form-data
```

Parameter:

| Name | Type  | Description       |
| ---- | ----- | ----------------- |
| file | Image | Skin lesion image |

Example response:

```json
{
  "success": true,
  "result": "Melanoma",
  "confidence_percent": 87.5,
  "model_name": "Exp3C - Fine-Tuned InceptionV3"
}
```

---

## Model Architecture

### Backbone

* InceptionV3 (pre-trained on ImageNet)
* Fine-tuned for binary classification

### Preprocessing Pipeline

1. Hair Removal (Blackhat Morphology + Inpainting)
2. Color Constancy (Shades of Gray)
3. Resize to 224 × 224 pixels
4. Image normalization

### Training Configuration

| Parameter        | Value                   |
| ---------------- | ----------------------- |
| Dataset          | 3,000 images            |
| Classes          | Melanoma / Non-Melanoma |
| Train-Test Split | 80% / 20%               |
| Batch Size       | 64                      |
| Epochs           | 15                      |
| Optimizer        | Adam                    |
| Learning Rate    | 1e-3                    |

---

## Usage

1. Start the Flask backend.
2. Open the web application.
3. Upload a dermoscopic skin lesion image.
4. Wait for the prediction process.
5. Review the classification result, confidence score, and model information displayed on the interface.

---

## Troubleshooting

### Missing Python packages

```text
ModuleNotFoundError: No module named 'flask'
```

Install the required dependencies:

```bash
pip install -r requirements.txt
```

---

### Model cannot be loaded

Ensure the model path configured in `backend/app.py` is correct.

```python
MODEL_PATH = BASE_DIR / "model" / "Exp3C_Model3_FineTuned_TrainPrep_TestPrep.h5"
```

---

### Unable to connect to backend

Verify that:

* The backend server is running.
* The API is available on port **5000**.
* `API_URL` inside `script.js` points to the correct backend address.

---

## Research Information

This application was developed as part of the research:

**"Evaluasi Pengaruh Color Constancy pada Klasifikasi Melanoma menggunakan Fine-Tuned CNN"**

Researchers:

* Daniel Sean Wesley Karamoy (01082230044)
* Fiolita Chresia Putri (01082230027)
* Rafelixa Reynard Isak (01082230017)

---

## License

This project is intended for academic research and educational purposes.

Please contact the authors before using the trained model or associated datasets for commercial applications.
