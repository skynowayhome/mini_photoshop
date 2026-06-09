import cv2
import numpy as np

class EdgeEngine:
    @staticmethod
    def threshold(img: np.ndarray, t_val: int) -> np.ndarray:
        """EP-01: Konversi ke citra biner. Piksel >= T menjadi putih, sisanya hitam."""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
        _, binary = cv2.threshold(gray, t_val, 255, cv2.THRESH_BINARY)
        return binary

    @staticmethod
    def canny(img: np.ndarray, t1: int, t2: int) -> np.ndarray:
        """EP-02: Deteksi tepi multi-tahap Canny."""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
        return cv2.Canny(gray, t1, t2)

    @staticmethod
    def sobel(img: np.ndarray) -> np.ndarray:
        """EP-03: Deteksi tepi menggunakan operator Sobel Gx dan Gy."""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
        gx = cv2.Sobel(gray, cv2.CV_64F, 1, 0, ksize=3)
        gy = cv2.Sobel(gray, cv2.CV_64F, 0, 1, ksize=3)
        magnitude = np.sqrt(gx**2 + gy**2)
        return cv2.convertScaleAbs(magnitude)

    @staticmethod
    def prewitt(img: np.ndarray) -> np.ndarray:
        """EP-04: Deteksi tepi menggunakan kernel Prewitt."""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
        kernelx = np.array([[1, 1, 1], [0, 0, 0], [-1, -1, -1]])
        kernely = np.array([[-1, 0, 1], [-1, 0, 1], [-1, 0, 1]])
        gx = cv2.filter2D(gray, cv2.CV_64F, kernelx)
        gy = cv2.filter2D(gray, cv2.CV_64F, kernely)
        magnitude = np.sqrt(gx**2 + gy**2)
        return cv2.convertScaleAbs(magnitude)

    @staticmethod
    def laplacian(img: np.ndarray) -> np.ndarray:
        """EP-06: Deteksi tepi orde kedua menggunakan operator Laplacian."""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
        lap = cv2.Laplacian(gray, cv2.CV_64F)
        return cv2.convertScaleAbs(lap)

    @staticmethod
    def morphology_erode(img: np.ndarray, ksize: int) -> np.ndarray:
        """EP-08: Operasi morfologi erosi (mengecilkan objek putih)."""
        kernel = np.ones((ksize, ksize), np.uint8)
        return cv2.erode(img, kernel, iterations=1)

    @staticmethod
    def morphology_dilate(img: np.ndarray, ksize: int) -> np.ndarray:
        """EP-09: Operasi morfologi dilasi (memperbesar objek putih)."""
        kernel = np.ones((ksize, ksize), np.uint8)
        return cv2.dilate(img, kernel, iterations=1)

    @staticmethod
    def robert(img: np.ndarray) -> np.ndarray:
        """EP-10: Deteksi tepi menggunakan operator Robert Cross."""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
        kernelx = np.array([[1, 0], [0, -1]], dtype=int)
        kernely = np.array([[0, 1], [-1, 0]], dtype=int)
        gx = cv2.filter2D(gray, cv2.CV_64F, kernelx)
        gy = cv2.filter2D(gray, cv2.CV_64F, kernely)
        magnitude = np.sqrt(gx**2 + gy**2)
        return cv2.convertScaleAbs(magnitude)

    @staticmethod
    def laplacian_of_gaussian(img: np.ndarray) -> np.ndarray:
        """EP-11: Deteksi tepi Laplacian of Gaussian (LoG)."""
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
        blur = cv2.GaussianBlur(gray, (3, 3), 0)
        log = cv2.Laplacian(blur, cv2.CV_64F)
        return cv2.convertScaleAbs(log)