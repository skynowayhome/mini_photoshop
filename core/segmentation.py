import cv2
import numpy as np

class SegmentationEngine:
    @staticmethod
    def otsu_threshold(img: np.ndarray) -> np.ndarray:
        """
        SG-01: Segmentasi berbasis nilai ambang global menggunakan metode Otsu.
        Sangat efektif jika citra memiliki histogram bimodal (dua puncak dominan).
        """
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
        # Thresholding dengan Otsu akan mencari nilai T optimal secara otomatis
        _, thresh = cv2.threshold(gray, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        return thresh

    @staticmethod
    def kmeans_clustering(img: np.ndarray, k: int = 3) -> np.ndarray:
        """
        SG-03: Segmentasi berbasis region menggunakan algoritma K-Means Clustering.
        Mengelompokkan piksel ke dalam 'k' warna/region yang dominan.
        """
        # Reshape citra menjadi array 2D (jumlah piksel x 3 warna BGR)
        pixel_values = img.reshape((-1, 3))
        pixel_values = np.float32(pixel_values)

        # Tentukan kriteria penghentian algoritma K-Means
        criteria = (cv2.TERM_CRITERIA_EPS + cv2.TERM_CRITERIA_MAX_ITER, 100, 0.2)
        
        # Jalankan K-Means
        _, labels, centers = cv2.kmeans(pixel_values, k, None, criteria, 10, cv2.KMEANS_RANDOM_CENTERS)
        
        # Konversi nilai tengah (centers) kembali ke 8-bit
        centers = np.uint8(centers)
        
        # Petakan kembali label ke citra asli
        segmented_data = centers[labels.flatten()]
        segmented_image = segmented_data.reshape((img.shape))
        
        return segmented_image