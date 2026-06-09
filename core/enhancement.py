import cv2
import numpy as np

class EnhancementEngine:
    @staticmethod
    def adjust_brightness(img: np.ndarray, beta: int) -> np.ndarray:
        """
        Menyesuaikan kecerahan citra.
        beta: rentang [-255, 255]
        """
        # Memastikan beta berada dalam batas
        beta = np.clip(beta, -255, 255)
        
        # Konversi ke int16 untuk menghindari overflow saat penjumlahan, lalu clip
        img_int16 = img.astype(np.int16)
        adjusted = np.clip(img_int16 + beta, 0, 255)
        
        return adjusted.astype(np.uint8)

    @staticmethod
    def adjust_contrast(img: np.ndarray, alpha: float) -> np.ndarray:
        """
        Menyesuaikan kontras citra.
        alpha: rentang [0.0, 3.0]
        """
        # Memastikan alpha berada dalam batas
        alpha = np.clip(alpha, 0.0, 3.0)
        
        # Konversi ke float32 untuk perkalian presisi
        img_float = img.astype(np.float32)
        adjusted = np.clip(alpha * img_float, 0, 255)
        
        return adjusted.astype(np.uint8)

    @staticmethod
    def histogram_equalization(img: np.ndarray) -> np.ndarray:
        """
        Meratakan distribusi kontras gambar (Histogram Equalization).
        """
        if len(img.shape) == 2:
            return cv2.equalizeHist(img)
        
        # Konversi BGR ke YCrCb agar warna tidak pudar/rusak
        ycrcb = cv2.cvtColor(img, cv2.COLOR_BGR2YCrCb)
        ycrcb[:, :, 0] = cv2.equalizeHist(ycrcb[:, :, 0])
        return cv2.cvtColor(ycrcb, cv2.COLOR_YCrCb2BGR)

    @staticmethod
    def sharpen(img: np.ndarray) -> np.ndarray:
        """
        Mempertajam citra menggunakan spatial filtering.
        """
        kernel = np.array([[0, -1, 0],
                           [-1, 5, -1],
                           [0, -1, 0]])
        return cv2.filter2D(img, -1, kernel)