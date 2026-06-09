import cv2
import numpy as np

class CompressionEngine:
    @staticmethod
    def simulate_jpeg_compression(img: np.ndarray, quality: int) -> np.ndarray:
        """
        CM-02: Simulasi kompresi JPEG. 
        Meng-encode citra ke dalam buffer memori dengan tingkat kualitas tertentu (1-100),
        kemudian men-decode kembali untuk melihat artefak penurunannya.
        """
        # Memastikan kualitas berada pada rentang yang valid
        quality = np.clip(quality, 1, 100)
        
        # Parameter encoding JPEG untuk OpenCV
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality]
        
        # Encode citra ke memori (buffer)
        result, encimg = cv2.imencode('.jpg', img, encode_param)
        
        if result:
            # Decode kembali dari memori untuk ditampilkan di GUI
            decimg = cv2.imdecode(encimg, 1)
            return decimg
        return img

    @staticmethod
    def simulate_rle(img: np.ndarray) -> np.ndarray:
        """
        Simulasi algoritma kompresi Run-Length Encoding (RLE) dan
        menampilkan hasil perhitungannya secara visual di atas gambar.
        """
        gray = cv2.cvtColor(img, cv2.COLOR_BGR2GRAY) if len(img.shape) == 3 else img
        original_size = gray.size
        encoded_size = 0
        
        for row in gray:
            count = 1
            prev = row[0]
            for pixel in row[1:]:
                if pixel == prev:
                    count += 1
                else:
                    encoded_size += 2 # 1 byte count, 1 byte value
                    prev = pixel
                    count = 1
            encoded_size += 2
            
        ratio = original_size / encoded_size if encoded_size > 0 else 1.0
        
        # Tambahkan visual text ke gambar untuk menunjukkan hasil
        result_img = img.copy()
        cv2.putText(result_img, "Simulasi RLE Selesai", (10, 30), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(result_img, f"Ukuran Asli: {original_size} bytes", (10, 60), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(result_img, f"RLE Estimasi: {encoded_size} bytes", (10, 90), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        cv2.putText(result_img, f"Rasio Kompresi: {ratio:.2f}x", (10, 120), cv2.FONT_HERSHEY_SIMPLEX, 0.7, (0, 255, 0), 2)
        
        return result_img