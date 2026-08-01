// Configuration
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
            
            // 3. Kirim gambar ke backend untuk prediksi
            predictImage(file);
        }
    });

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
                    "❌ Tidak dapat terhubung ke server. Pastikan backend Flask sudah berjalan di port 5000.\n\n" +
                    "Cara menjalankan backend:\n" +
                    "1. Buka terminal/command prompt\n" +
                    "2. Masuk ke folder backend: cd APP/Melanoma-Classification/backend\n" +
                    "3. Jalankan: python app.py"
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

        // 3. Confidence Interpretation dengan konteks medis
        let interpretationText = "";
        
        if (data.is_melanoma) {
            // Prediksi: Melanoma
            if (data.confidence >= 0.85) {
                interpretationText = "Tingkat kepercayaan TINGGI - Model sangat yakin ini adalah melanoma. Segera konsultasi dengan dokter kulit.";
            } else if (data.confidence >= 0.70) {
                interpretationText = "Tingkat kepercayaan SEDANG-TINGGI - Model cukup yakin ini adalah melanoma. Disarankan pemeriksaan medis sesegera mungkin.";
            } else if (data.confidence >= 0.50) {
                interpretationText = "Tingkat kepercayaan SEDANG - Model mendeteksi kemungkinan melanoma. Konsultasi dengan dokter untuk evaluasi lebih lanjut sangat disarankan.";
            }
        } else {
            // Prediksi: Non-Melanoma
            if (data.confidence >= 0.85) {
                interpretationText = "Tingkat kepercayaan TINGGI - Model sangat yakin ini bukan melanoma. Tetap lakukan pemeriksaan rutin.";
            } else if (data.confidence >= 0.70) {
                interpretationText = "Tingkat kepercayaan SEDANG-TINGGI - Model cukup yakin ini bukan melanoma. Monitor perubahan pada lesi secara berkala.";
            } else if (data.confidence >= 0.50) {
                interpretationText = "Tingkat kepercayaan SEDANG - Model menilai kemungkinan bukan melanoma, namun tetap waspada terhadap perubahan bentuk, warna, atau ukuran.";
            }
        }
        
        // Tambahan untuk confidence rendah (edge cases)
        if (data.confidence < 0.50) {
            interpretationText = "Tingkat kepercayaan RENDAH - Model tidak yakin. Gambar mungkin kurang jelas atau memiliki karakteristik yang membingungkan. Coba upload gambar yang lebih fokus atau konsultasi langsung dengan dokter.";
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
     * Tampilkan pesan error
     */
    function showError(message) {
        resultSection.style.display = "block";
        loader.style.display = "none";
        resultContent.style.display = "none";
        errorMessage.textContent = message;
        errorMessage.style.display = "block";
    }
});