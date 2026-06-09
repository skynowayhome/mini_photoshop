import numpy as np

class HistoryManager:
    def __init__(self, max_steps: int = 20):
        """
        Inisialisasi History Manager dengan batas maksimal langkah (default: 20).
        """
        self.undo_stack = []
        self.redo_stack = []
        self.max_steps = max_steps

    def save_state(self, img: np.ndarray):
        """
        Menyimpan snapshot array citra ke dalam undo stack setiap kali ada operasi baru.
        """
        if img is None:
            return

        # Simpan salinan (copy) citra agar referensinya tidak tertimpa
        self.undo_stack.append(img.copy())
        
        # Hapus elemen paling tua (indeks 0) jika stack melebihi batas maksimal
        if len(self.undo_stack) > self.max_steps:
            self.undo_stack.pop(0)
        
        # Setiap kali ada manipulasi gambar *baru*, state masa depan (redo) menjadi tidak valid
        self.redo_stack.clear()

    def undo(self, current_img: np.ndarray) -> np.ndarray:
        """
        Menarik state sebelumnya dari undo_stack dan mengembalikan citra tersebut.
        Citra yang saat ini ada di layar akan dipindahkan ke redo_stack.
        """
        if not self.undo_stack:
            return current_img  # Tidak ada riwayat untuk di-undo
            
        # Simpan state layar saat ini ke redo stack sebelum mundur
        self.redo_stack.append(current_img.copy())
        
        # Keluarkan riwayat terakhir dan jadikan sebagai state saat ini
        return self.undo_stack.pop()

    def redo(self, current_img: np.ndarray) -> np.ndarray:
        """
        Menarik state masa depan dari redo_stack dan mengembalikan citra tersebut.
        Citra yang saat ini ada di layar akan dikembalikan ke undo_stack.
        """
        if not self.redo_stack:
            return current_img  # Tidak ada riwayat untuk di-redo
            
        # Simpan state layar saat ini ke undo stack sebelum maju
        self.undo_stack.append(current_img.copy())
        
        # Keluarkan state masa depan dan jadikan sebagai state saat ini
        return self.redo_stack.pop()
        
    def clear(self):
        """
        Membersihkan seluruh memori history.
        Biasanya dipanggil saat gambar awal di-reset atau gambar baru dibuka.
        """
        self.undo_stack.clear()
        self.redo_stack.clear()