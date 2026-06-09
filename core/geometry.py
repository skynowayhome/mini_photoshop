import cv2
import numpy as np

class GeometryEngine:
    @staticmethod
    def rotate(img: np.ndarray, angle: float) -> np.ndarray:
        """
        Merotasi citra berdasarkan sudut yang diberikan.
        """
        h, w = img.shape[:2]
        # Menghitung titik pusat citra
        center = (w // 2, h // 2)
        
        # Bangun matriks rotasi affine
        M = cv2.getRotationMatrix2D(center, angle, 1.0)
        
        # Terapkan rotasi menggunakan warpAffine
        return cv2.warpAffine(img, M, (w, h))

    @staticmethod
    def flip(img: np.ndarray, mode: str) -> np.ndarray:
        """
        Membalikkan citra.
        mode='h' untuk horizontal, mode='v' untuk vertikal.
        """
        if mode == 'h':
            # flipCode = 1 untuk horizontal
            return cv2.flip(img, 1)
        elif mode == 'v':
            return cv2.flip(img, 0)
        return img

    @staticmethod
    def translate(img: np.ndarray, tx: int, ty: int) -> np.ndarray:
        """Translasi (menggeser) posisi citra."""
        h, w = img.shape[:2]
        M = np.float32([[1, 0, tx], [0, 1, ty]])
        return cv2.warpAffine(img, M, (w, h))

    @staticmethod
    def resize_image(img: np.ndarray, new_w: int, new_h: int) -> np.ndarray:
        """Mengubah ukuran (scaling) citra menggunakan interpolasi bilinear."""
        if new_w <= 0 or new_h <= 0:
            return img
        return cv2.resize(img, (new_w, new_h), interpolation=cv2.INTER_LINEAR)

    @staticmethod
    def crop(img: np.ndarray, x: int, y: int, w: int, h: int) -> np.ndarray:
        """Memotong area tertentu pada citra."""
        img_h, img_w = img.shape[:2]
        x1, y1 = max(0, x), max(0, y)
        x2, y2 = min(img_w, x + w), min(img_h, y + h)
        if x2 <= x1 or y2 <= y1:
            return img
        return img[y1:y2, x1:x2]