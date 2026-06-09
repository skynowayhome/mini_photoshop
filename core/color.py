import cv2
import numpy as np

class ColorEngine:
    @staticmethod
    def to_grayscale(img: np.ndarray) -> np.ndarray:
        """
        CP-01: Konversi citra berwarna ke grayscale. 
        Menggunakan formula luminance standar Y = 0.299R + 0.587G + 0.114B (di-handle otomatis oleh OpenCV).
        """
        if len(img.shape) == 3:
            return cv2.cvtColor(img, cv2.COLOR_BGR2GRAY)
        return img

    @staticmethod
    def split_channels(img: np.ndarray):
        """
        CP-02: Pemisahan kanal warna B, G, R menjadi tiga citra tersendiri.
        OpenCV secara default menggunakan BGR, jadi urutan kembaliannya dibalik menjadi R, G, B.
        """
        if len(img.shape) == 3:
            b, g, r = cv2.split(img)
            return r, g, b
        return img, img, img

    @staticmethod
    def adjust_hue_saturation(img: np.ndarray, hue_shift: int, sat_scale: float) -> np.ndarray:
        """
        CP-03: Penyesuaian Hue dan Saturation sederhana dengan konversi ruang warna ke HSV.
        """
        if len(img.shape) != 3:
            return img # Tidak bisa mengubah hue/saturation pada gambar grayscale
            
        hsv_img = cv2.cvtColor(img, cv2.COLOR_BGR2HSV).astype(np.float32)
        
        # Ekstrak channel H, S, V
        h, s, v = cv2.split(hsv_img)
        
        # Sesuaikan Hue (OpenCV Hue range: 0-179)
        h = np.mod(h + hue_shift, 180)
        
        # Sesuaikan Saturation
        s = np.clip(s * sat_scale, 0, 255)
        
        # Gabungkan kembali dan konversi ke uint8 BGR
        hsv_adjusted = cv2.merge([h, s, v])
        hsv_adjusted = np.clip(hsv_adjusted, 0, 255).astype(np.uint8)
        
        return cv2.cvtColor(hsv_adjusted, cv2.HSV2BGR)