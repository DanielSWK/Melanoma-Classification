// Configuration
const USE_DEMO_MODE = true;  // Set false jika backend sudah jalan
const API_URL = "http://localhost:5000";  // Flask backend URL

// Menunggu seluruh konten HTML dimuat sebelum menjalankan skrip
document.addEventListener("DOMContentLoaded", () => {
    
    // Mendapatkan elemen-elemen penting dari HTML
    const uploadInput = document.getElementById("upload-input");
    const imagePreview = document.getElementById("image-preview");
    const previewPlaceholder = document.getElementById("preview-placeholder");
    const resultSection = document.getElementById("result-section");
    const loader = document.getElementById("loader");
    const resultContent = document.getElementById("result-content");
    const resultText = document.getElementById("result-text");
    const confidenceBar = document.getElementById("confidence-bar");
    const confidenceValue = document.getElementById("confidence-value");
    const confidenceInterpretation = document.getElementById("confidence-interpretation");
    const errorMessage = document.getElementById("error-message");
    const detectionResult = document.querySelector(".detection-result");

    // Menambahkan event listener ke tombol unggah
    uploadInput.addEventListener("change", (event) => {
        const file = event.target.files[0];
        
        if (file) {
            // Validasi tipe file
            if (!file.type.startsWith('image/')) {
                showError("File yang diunggah bukan gambar. Silakan pilih file gambar (JPG, PNG, dll).");
                return;
            }

            // Validasi ukuran file (max 10MB)
            if (file.size > 10 * 1024 * 1024) {
                showError("Ukuran file terlalu besar (maksimal 10MB). Silakan pilih gambar yang lebih kecil.");
                return;
            }

            // 1. Menampilkan Pratinjau Gambar
            const reader = new FileReader();
            reader.onload = (e) => {
                imagePreview.src = e.target.result;
                imagePreview.style.display = "block";
                previewPlaceholder.style.display = "none";
            };
            reader.readAsDataURL(file);

            // 2. Menampilkan bagian hasil dan loader
            resultSection.style.display = "block";
            resultContent.style.display = "none";
            loader.style.display = "block";
            errorMessage.style.display = "none";
            
            // 3. Kirim gambar ke backend atau gunakan demo mode
            if (USE_DEMO_MODE) {
                predictImageDemo(file);
            } else {
                predictImage(file);
            }
        }
    });

    /**
     * DEMO MODE: Simulasi prediksi tanpa backend
     * Untuk testing UI saja - BUKAN prediksi asli
     */
    function predictImageDemo(imageFile) {
        console.log("🎭 DEMO MODE - Simulasi prediksi (bukan model asli)");
        
        // Simulasi loading 2 detik
        setTimeout(() => {
            // Random prediction untuk demo
            const isMelanoma = Math.random() > 0.5;
            const confidence = 0.6 + Math.random() * 0.3; // 60-90%
            
            const demoData = {
                success: true,
                result: isMelanoma ? "Melanoma" : "Non-Melanoma",
                is_melanoma: isMelanoma,
                raw_prediction: isMelanoma ? confidence : (1 - confidence),
                confidence: confidence,
                confidence_percent: parseFloat((confidence * 100).toFixed(1)),
                interpretation: confidence >= 0.7 ? "Tingkat kepercayaan tinggi" : "Tingkat kepercayaan sedang",
                warning: null,
                threshold: 0.5,
                model_name: "DEMO MODE - Exp3C (Simulasi)",
                model_metrics: {
                    accuracy: 89.5,
                    precision: 90.4,
                    recall: 88.3,
                    f1_score: 89.4
                }
            };
            
            // Tampilkan banner demo
            showDemoBanner();
            
            // Tampilkan hasil
            displayResults(demoData);
        }, 2000);
    }

    /**
     * Kirim gambar ke Flask backend untuk prediksi menggunakan model Exp3C
     */
    async function predictImage(imageFile) {
        try {
            console.log("Mengirim gambar ke backend untuk prediksi...");

            // Buat FormData untuk upload file
            const formData = new FormData();
            formData.append('file', imageFile);

            // Kirim request ke backend
            const response = await fetch(`${API_URL}/predict`, {
                method: 'POST',
                body: formData
            });

            // Parse response
            const data = await response.json();

            if (!response.ok) {
                // Handle error dari backend
                throw new Error(data.message || 'Terjadi kesalahan saat memproses gambar');
            }

            // Tampilkan hasil
            displayResults(data);

        } catch (error) {
            console.error("Error:", error);
            
            // Cek apakah error karena backend tidak berjalan
            if (error.message.includes('Failed to fetch')) {
                showError(
                    "❌ Tidak dapat terhubung ke server backend.\n\n" +
                    "CARA MENJALANKAN BACKEND:\n" +
                    "1. Buka terminal baru\n" +
                    "2. cd APP/Melanoma-Classification/backend\n" +
                    "3. python app.py\n\n" +
                    "ATAU gunakan DEMO MODE:\n" +
                    "Set USE_DEMO_MODE = true di script.js (baris 2)"
                );
            } else {
                showError(`Terjadi kesalahan: ${error.message}`);
            }
        }
    }

    /**
     * Tampilkan hasil prediksi dari backend
     */
    function displayResults(data) {
        // Sembunyikan loader
        loader.style.display = "none";
        resultContent.style.display = "block";

        // 1. Detection Result
        detectionResult.classList.remove("result-melanoma", "result-non-melanoma");
        
        if (data.is_melanoma) {
            resultText.textContent = "🔴 MELANOMA TERDETEKSI";
            detectionResult.classList.add("result-melanoma");
        } else {
            resultText.textContent = "🟢 NON-MELANOMA";
            detectionResult.classList.add("result-non-melanoma");
        }

        // 2. Confidence Bar
        const confidencePercent = data.confidence_percent;
        confidenceBar.style.width = `${confidencePercent}%`;
        confidenceValue.textContent = `${confidencePercent}%`;

        // 3. Confidence Interpretation
        let interpretationText = data.interpretation;
        
        // Tambahkan threshold interpretation
        if (data.confidence >= 0.7) {
            interpretationText += " - Model sangat yakin dengan hasil ini";
        } else if (data.confidence >= 0.5) {
            interpretationText += " - Disarankan untuk pemeriksaan lebih lanjut";
        } else {
            interpretationText += " - Gambar mungkin perlu diambil ulang dengan lebih jelas";
        }
        
        confidenceInterpretation.textContent = interpretationText;

        // 4. Warning (jika ada)
        if (data.warning) {
            errorMessage.textContent = `⚠️ ${data.warning}`;
            errorMessage.style.display = "block";
        } else {
            errorMessage.style.display = "none";
        }

        // 5. Log detail untuk debugging
        console.log("Prediction Details:", {
            result: data.result,
            confidence: `${confidencePercent}%`,
            raw_prediction: data.raw_prediction,
            threshold: data.threshold,
            model: data.model_name
        });
    }

    /**
     * Tampilkan banner demo mode
     */
    function showDemoBanner() {
        const banner = document.createElement('div');
        banner.style.cssText = `
            background-color: #fff3cd;
            border: 2px solid #ffc107;
            padding: 10px;
            margin-bottom: 15px;
            border-radius: 8px;
            text-align: center;
            font-weight: bold;
            color: #856404;
        `;
        banner.textContent = '🎭 DEMO MODE - Hasil ini adalah simulasi, bukan prediksi model asli';
        
        const firstChild = resultContent.firstElementChild;
        resultContent.insertBefore(banner, firstChild);
    }

    /**
     * Tampilkan pesan error
     */
    function showError(message) {
        resultSection.style.display = "block";
        loader.style.display = "none";
        resultContent.style.display = "none";
        errorMessage.style.cssText = "display: block; white-space: pre-line;";
        errorMessage.textContent = message;
    }
});
