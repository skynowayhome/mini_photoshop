"""
CNN Object Recognizer untuk Mini Photoshop
==========================================
Menggunakan model MobileNetV2 Transfer Learning untuk klasifikasi gambar
ke dalam 4 kategori: Anjing, Kucing, Manusia, Mobil.

Pipeline preprocessing (HARUS sama persis dengan training):
  1. BGR → RGB (OpenCV menggunakan BGR, model mengharapkan RGB)
  2. Resize ke 224×224 (input size MobileNetV2)
  3. Konversi ke float32
  4. preprocess_input MobileNetV2 (scale ke [-1, 1])
"""

import os
import cv2
import numpy as np

# Penanganan error jika tensorflow belum diinstal
try:
    import tensorflow as tf  # type: ignore
    from tensorflow.keras.applications.mobilenet_v2 import preprocess_input  # type: ignore
    TF_AVAILABLE = True
except ImportError:
    TF_AVAILABLE = False


class CNNRecognizer:
    """
    CNN-based object recognizer menggunakan MobileNetV2 transfer learning.
    Model dilatih pada CIFAR-10/100 dan di-deploy sebagai file .h5.
    """

    # Urutan kelas HARUS sama dengan saat training
    CLASS_NAMES = ['Anjing', 'Kucing', 'Manusia', 'Mobil']
    IMG_SIZE = 224
    CONFIDENCE_THRESHOLD = 30.0  # Di bawah ini → "Tidak Dikenali"

    def __init__(self, model_path='models/object_classifier.h5'):
        # Resolve path relatif terhadap root project
        if not os.path.isabs(model_path):
            base_dir = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
            model_path = os.path.join(base_dir, model_path)
        self.model_path = model_path
        self.model = None

    def load_model(self) -> tuple:
        """
        Memuat model CNN dari file .h5.
        Returns: (success: bool, message: str)
        """
        if not TF_AVAILABLE:
            return False, "TensorFlow tidak terinstal di environment ini."

        if not os.path.exists(self.model_path):
            return False, f"File model tidak ditemukan: {self.model_path}"

        try:
            self.model = tf.keras.models.load_model(self.model_path)
            return True, "Model CNN berhasil dimuat."
        except Exception as e:
            return False, f"Gagal memuat model: {str(e)}"

    def _preprocess(self, img: np.ndarray) -> np.ndarray:
        """
        Preprocessing gambar untuk inferensi model.
        Pipeline HARUS cocok dengan training:
          BGR → RGB → Resize 224×224 → float32 → preprocess_input [-1,1]
        """
        # Handle gambar grayscale (1 channel)
        if len(img.shape) == 2:
            img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
        # Handle gambar BGRA (4 channel)
        elif img.shape[2] == 4:
            img = cv2.cvtColor(img, cv2.COLOR_BGRA2BGR)

        # Konversi BGR → RGB (OpenCV → TensorFlow)
        img_rgb = cv2.cvtColor(img, cv2.COLOR_BGR2RGB)

        # Resize ke ukuran input model
        resized = cv2.resize(
            img_rgb, (self.IMG_SIZE, self.IMG_SIZE),
            interpolation=cv2.INTER_AREA
        )

        # Konversi ke float32 dan terapkan preprocessing MobileNetV2
        # preprocess_input mengubah [0, 255] → [-1, 1]
        input_array = resized.astype(np.float32)
        input_array = preprocess_input(input_array)

        # Tambah dimensi batch: (224, 224, 3) → (1, 224, 224, 3)
        return np.expand_dims(input_array, axis=0)

    def predict(self, img: np.ndarray) -> dict:
        """
        Prediksi kelas objek dari gambar.

        Returns dict dengan:
          - label: nama kelas prediksi (atau "Tidak Dikenali" jika di bawah threshold)
          - confidence: persentase kepercayaan (0-100)
          - top_predictions: daftar top-3 prediksi dengan label dan confidence
        """
        if not TF_AVAILABLE:
            return {"error": "TensorFlow tidak tersedia."}

        if self.model is None:
            return {"error": "Model belum dimuat. Klik 'Load Model' terlebih dahulu."}

        if img is None or img.size == 0:
            return {"error": "Gambar kosong atau tidak valid."}

        try:
            # Preprocessing (pipeline sama dengan training)
            input_batch = self._preprocess(img)

            # Jalankan inferensi
            predictions = self.model.predict(input_batch, verbose=0)
            probabilities = predictions[0]

            # Ambil top-3 prediksi untuk transparansi
            top_indices = np.argsort(probabilities)[::-1]
            top_k = min(3, len(self.CLASS_NAMES))

            top_predictions = []
            for idx in top_indices[:top_k]:
                top_predictions.append({
                    "label": self.CLASS_NAMES[idx],
                    "confidence": round(float(probabilities[idx] * 100), 2)
                })

            # Prediksi terbaik
            best_idx = top_indices[0]
            best_confidence = float(probabilities[best_idx] * 100)

            # Terapkan confidence threshold
            if best_confidence < self.CONFIDENCE_THRESHOLD:
                label = "Tidak Dikenali"
            else:
                label = self.CLASS_NAMES[best_idx]

            return {
                "label": label,
                "confidence": round(best_confidence, 2),
                "top_predictions": top_predictions
            }
        except Exception as e:
            return {"error": f"Kesalahan saat prediksi: {str(e)}"}