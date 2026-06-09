import cv2
import numpy as np

class HistogramAnalyzer:
    @staticmethod
    def calc_grayscale_hist(img: np.ndarray) -> np.ndarray:
        """
        HA-01: Menghitung distribusi intensitas piksel (0-255) untuk citra Grayscale.
        """
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
        # cv2.calcHist(images, channels, mask, histSize, ranges)
        hist = cv2.calcHist([gray], [0], None, [256], [0, 256])
        return hist

    @staticmethod
    def calc_rgb_hist(img: np.ndarray):
        """
        HA-02: Menghitung histogram secara terpisah untuk kanal R, G, dan B.
        Mengembalikan tuple (hist_b, hist_g, hist_r).
        """
        if len(img.shape) != 3:
            return None, None, None
            
        hist_b = cv2.calcHist([img], [0], None, [256], [0, 256])
        hist_g = cv2.calcHist([img], [1], None, [256], [0, 256])
        hist_r = cv2.calcHist([img], [2], None, [256], [0, 256])
        
        return hist_b, hist_g, hist_r