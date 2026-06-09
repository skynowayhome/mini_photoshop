import cv2
import numpy as np

class RestorationEngine:
    @staticmethod
    def apply_gaussian_blur(img: np.ndarray, sigma: float) -> np.ndarray:
        """
        NR-01: Filter Gaussian dengan kernel yang dikonfigurasi melalui sigma.
        OpenCV akan otomatis menghitung ukuran kernel optimal jika ksize=(0,0).
        """
        return cv2.GaussianBlur(img, (0, 0), sigmaX=sigma)

    @staticmethod
    def apply_median_filter(img: np.ndarray, ksize: int) -> np.ndarray:
        """
        NR-02: Filter median untuk noise impulsif (seperti salt & pepper).
        Ukuran kernel (ksize) harus bernilai ganjil (3, 5, 7, dst).
        """
        if ksize % 2 == 0:
            ksize += 1  # Pastikan ksize selalu ganjil
        return cv2.medianBlur(img, ksize)

    @staticmethod
    def add_salt_and_pepper_noise(img: np.ndarray, prob: float = 0.05) -> np.ndarray:
        """
        NR-03: Menambahkan noise salt & pepper untuk keperluan demonstrasi/simulasi.
        """
        noisy_img = np.copy(img)
        # Menghitung jumlah piksel yang akan diubah
        num_salt = np.ceil(prob * img.size * 0.5)
        num_pepper = np.ceil(prob * img.size * 0.5)

        # Menambahkan Salt (Piksel Putih)
        coords = [np.random.randint(0, i - 1, int(num_salt)) for i in img.shape]
        noisy_img[tuple(coords)] = 255

        # Menambahkan Pepper (Piksel Hitam)
        coords = [np.random.randint(0, i - 1, int(num_pepper)) for i in img.shape]
        noisy_img[tuple(coords)] = 0
        return noisy_img