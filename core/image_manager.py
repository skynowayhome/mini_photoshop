import cv2
import numpy as np
from core.history import HistoryManager

class ImageManager:
    def __init__(self):
        self.original_image = None
        self.current_image = None
        self.file_path = None
        
        # Menginisialisasi modul History dengan aturan maksimal 20 langkah
        self.history = HistoryManager(max_steps=20)

    def load_image(self, path: str):
        self.file_path = path
        # Buka gambar menggunakan OpenCV
        img = cv2.imread(path)
        if img is not None:
            self.original_image = img.copy()
            self.current_image = img.copy()
            self.history.clear()  # Bersihkan memori saat gambar baru dibuka
            return True
        return False

    def reset_image(self):
        if self.original_image is not None:
            self.current_image = self.original_image.copy()
            self.history.clear()  # Bersihkan memori saat gambar di-reset

    def apply_operation(self, new_image: np.ndarray):
        """
        Metode ini harus dipanggil oleh GUI setiap kali sebuah modifikasi
        selesai diterapkan (misal: saat tombol 'Apply' ditekan).
        """
        if self.current_image is not None:
            # Simpan kondisi sebelum diubah ke dalam memori Undo
            self.history.save_state(self.current_image)
            # Terapkan gambar baru
            self.current_image = new_image.copy()

    def undo(self):
        if self.current_image is not None:
            self.current_image = self.history.undo(self.current_image)

    def redo(self):
        if self.current_image is not None:
            self.current_image = self.history.redo(self.current_image)