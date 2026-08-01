# 🎯 PANDUAN MENJALANKAN WEBSITE MELANOMA CLASSIFICATION

## ❌ MASALAH YANG DITEMUKAN

Hasil tidak muncul karena **Backend Flask tidak berjalan**.

Website mencoba connect ke `http://localhost:5000/predict` tapi tidak ada server yang mendengarkan di port tersebut.

---

## 📁 PENJELASAN FOLDER BACKEND

### **Apa itu Backend?**
Backend adalah **server Python** yang menjalankan model AI Anda.

### **Mengapa Perlu Backend?**
1. **Model TensorFlow (.h5)** hanya bisa dijalankan di Python
2. JavaScript di browser **tidak bisa** langsung load model `.h5`
3. Backend melakukan **preprocessing** yang sama seperti saat training:
   - Hair Removal
   - Color Constancy
   - Resize ke 224×224
   - Normalization

### **Isi Folder Backend:**

**1. `app.py` (Flask Server)**
- Load model `Exp3C_Model3_FineTuned_TrainPrep_TestPrep.h5`
- Menerima upload gambar dari website
- Preprocessing gambar (hair removal, color constancy, resize)
- Prediksi menggunakan model
- Return hasil (melanoma/non-melanoma, confidence score)

**2. `requirements.txt`**
- Daftar library Python yang dibutuhkan:
  - Flask (web framework)
  - TensorFlow (deep learning)
  - OpenCV (image processing)
  - NumPy (array operations)

---

## 🚀 CARA MENJALANKAN

### **OPSI 1: Jalankan Backend Flask (REAL PREDICTION)**

**Step 1: Buka Terminal Baru**
- Jangan gunakan terminal yang sama dengan Live Server
- Buka Command Prompt atau PowerShell baru

**Step 2: Masuk ke folder backend**
```powershell
cd "c:\Users\rafel\Desktop\SEM 5\Advance Machine Learning\MODEL DATA SCIENCE\APP\Melanoma-Classification\backend"
```

**Step 3: Install dependencies (jika belum)**
```powershell
pip install flask flask-cors tensorflow opencv-python numpy
```

**Step 4: Jalankan backend**
```powershell
python app.py
```

**Step 5: Backend sudah jalan jika muncul:**
```
================================================================================
🚀 MELANOMA CLASSIFICATION BACKEND
================================================================================
Model: Exp3C - Fine-Tuned InceptionV3
Accuracy: 89.5%
Port: 5000
Endpoints:
  - GET  /health      : Health check
  - POST /predict     : Predict melanoma from image
  - GET  /model-info  : Get model information
================================================================================

⚠️  CORS enabled - frontend dapat mengakses API dari origin lain

✅ Server ready! Waiting for requests...

 * Running on http://0.0.0.0:5000
```

**Step 6: Buka website di Live Server**
- Website sekarang bisa connect ke backend
- Upload gambar akan menghasilkan prediksi asli dari model Exp3C

---

### **OPSI 2: Demo Mode (SIMULASI - Tanpa Backend)**

Jika Anda ingin test UI tanpa menjalankan backend:

**Step 1: Update index.html**
Ganti baris ini di `<head>`:
```html
<script src="script.js"></script>
```

Jadi:
```html
<script src="script-with-demo.js"></script>
```

**Step 2: Buka website**
- Website akan menggunakan prediksi random untuk demo
- Muncul banner "DEMO MODE - Hasil adalah simulasi"
- Tidak perlu backend Flask

**⚠️ CATATAN:** Demo mode bukan prediksi asli, hanya untuk test UI!

---

## 🔍 TROUBLESHOOTING

### **Error: ModuleNotFoundError: No module named 'flask'**
```powershell
pip install flask flask-cors
```

### **Error: ModuleNotFoundError: No module named 'tensorflow'**
```powershell
# Jika punya GPU:
pip install tensorflow

# Jika CPU only (lebih ringan):
pip install tensorflow-cpu
```

### **Error: Model not loaded**
Pastikan path model benar di `backend/app.py` baris 23:
```python
MODEL_PATH = BASE_DIR / "model" / "Exp3C_Model3_FineTuned_TrainPrep_TestPrep.h5"
```

### **Port 5000 sudah digunakan**
Ganti port di 2 tempat:

**1. backend/app.py (baris terakhir):**
```python
app.run(debug=True, host='0.0.0.0', port=5001)  # Ubah ke 5001
```

**2. script.js (baris 2):**
```javascript
const API_URL = "http://localhost:5001";  // Ubah ke 5001
```

### **Website masih error setelah backend jalan**
1. Cek apakah backend benar-benar jalan di terminal
2. Refresh halaman website (Ctrl+R)
3. Buka Console di browser (F12) untuk lihat error
4. Test endpoint: buka `http://localhost:5000/health` di browser

---

## 📊 ALUR KERJA WEBSITE

```
User Upload Gambar
        ↓
[Frontend: script.js]
        ↓
Kirim ke http://localhost:5000/predict
        ↓
[Backend: app.py]
        ↓
1. Load gambar
2. Preprocessing (hair removal, color constancy, resize)
3. Prediksi dengan model Exp3C
4. Return JSON result
        ↓
[Frontend: script.js]
        ↓
Tampilkan hasil:
- Detection (Melanoma/Non-Melanoma)
- Confidence Score Bar
- Metrics
- Insight
```

---

## ✅ CHECKLIST

Untuk memastikan semuanya jalan:

- [ ] Backend Flask berjalan di port 5000
- [ ] Terminal menampilkan "Server ready! Waiting for requests..."
- [ ] Website dibuka di Live Server
- [ ] Upload gambar menampilkan preview
- [ ] Loader muncul saat processing
- [ ] Hasil tampil dengan confidence score
- [ ] Tidak ada error di Console browser (F12)

---

## 📞 JIKA MASIH BERMASALAH

1. Screenshot error di Console browser (F12)
2. Screenshot terminal backend
3. Pastikan tidak ada firewall yang block port 5000
4. Coba gunakan Demo Mode dulu untuk test UI

---

**Last Updated:** November 18, 2025
