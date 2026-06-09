"""
Mini Photoshop Web - Flask Backend
Mengintegrasikan seluruh core engine Python ke dalam web server.
Semua fungsi pengolahan citra tetap menggunakan modul Python yang sama.
"""

import os
import io
import base64
import numpy as np
import cv2
from flask import Flask, render_template, request, jsonify, send_file

# Import Core Engine (100% tidak diubah)
from core.image_manager import ImageManager
from core.enhancement import EnhancementEngine
from core.geometry import GeometryEngine
from core.restoration import RestorationEngine
from core.edge import EdgeEngine
from core.color import ColorEngine
from core.segmentation import SegmentationEngine
from core.compression import CompressionEngine
from core.histogram import HistogramAnalyzer
from core.cnn_recognizer import CNNRecognizer

app = Flask(__name__)
app.config['MAX_CONTENT_LENGTH'] = 16 * 1024 * 1024  # Batas upload 16MB

# === State Global (per session sederhana) ===
image_manager = ImageManager()
cnn = CNNRecognizer()
master_image = None  # Gambar asli pertama kali dimuat


def img_to_base64(img):
    """Konversi numpy array (BGR/Grayscale) ke base64 PNG string."""
    if img is None:
        return None
    _, buffer = cv2.imencode('.png', img)
    return base64.b64encode(buffer).decode('utf-8')


# ============================================================
# ROUTE: Halaman Utama
# ============================================================
@app.route('/')
def index():
    return render_template('index.html')


# ============================================================
# API: Upload gambar dari komputer pengguna
# ============================================================
@app.route('/api/upload', methods=['POST'])
def upload_image():
    global master_image

    if 'file' not in request.files:
        return jsonify({'error': 'Tidak ada file yang dipilih'}), 400

    file = request.files['file']
    if file.filename == '':
        return jsonify({'error': 'Nama file kosong'}), 400

    # Baca file ke memory dan decode dengan OpenCV
    file_bytes = np.frombuffer(file.read(), np.uint8)
    img = cv2.imdecode(file_bytes, cv2.IMREAD_COLOR)

    if img is None:
        return jsonify({'error': 'Format file tidak didukung'}), 400

    image_manager.original_image = img.copy()
    image_manager.current_image = img.copy()
    image_manager.history.clear()
    master_image = img.copy()

    return jsonify({
        'success': True,
        'message': f'Gambar "{file.filename}" berhasil dimuat!',
        'original': img_to_base64(master_image),
        'current': img_to_base64(image_manager.current_image),
        'width': img.shape[1],
        'height': img.shape[0]
    })


# ============================================================
# API: Muat gambar sampel dari folder assets
# ============================================================
@app.route('/api/sample/<filename>')
def load_sample(filename):
    global master_image

    assets_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
    file_path = os.path.join(assets_dir, filename)

    if not os.path.exists(file_path):
        return jsonify({'error': f'File sampel "{filename}" tidak ditemukan'}), 404

    img = cv2.imread(file_path)
    if img is None:
        return jsonify({'error': 'Gagal memuat gambar'}), 500

    image_manager.original_image = img.copy()
    image_manager.current_image = img.copy()
    image_manager.file_path = file_path
    image_manager.history.clear()
    master_image = img.copy()

    return jsonify({
        'success': True,
        'message': f'Gambar sampel "{filename}" berhasil dimuat!',
        'original': img_to_base64(master_image),
        'current': img_to_base64(image_manager.current_image),
        'width': img.shape[1],
        'height': img.shape[0]
    })


# ============================================================
# API: Daftar gambar sampel yang tersedia
# ============================================================
@app.route('/api/samples')
def list_samples():
    assets_dir = os.path.join(os.path.dirname(os.path.abspath(__file__)), 'assets')
    samples = []
    if os.path.exists(assets_dir):
        for f in sorted(os.listdir(assets_dir)):
            if f.lower().endswith(('.jpg', '.jpeg', '.png', '.bmp')):
                samples.append(f)
    return jsonify({'samples': samples})


# ============================================================
# API: Slider Adjustments (real-time preview)
# brightness, contrast, rotation, blur, jpeg_quality
# ============================================================
@app.route('/api/adjust', methods=['POST'])
def adjust_sliders():
    if image_manager.original_image is None:
        return jsonify({'error': 'Belum ada gambar yang dimuat'}), 400

    data = request.get_json()
    beta = int(data.get('brightness', 0))
    alpha = float(data.get('contrast', 1.0))
    rotation = int(data.get('rotation', 0))
    sigma = float(data.get('blur', 0.0))
    quality = int(data.get('jpeg_quality', 100))

    # Rantai pemrosesan dari gambar original (sama seperti on_slider_change di GUI)
    base_img = image_manager.original_image.copy()

    img_processed = EnhancementEngine.adjust_brightness(base_img, beta)
    img_processed = EnhancementEngine.adjust_contrast(img_processed, alpha)

    if rotation > 0:
        img_processed = GeometryEngine.rotate(img_processed, rotation)
    if sigma > 0:
        img_processed = RestorationEngine.apply_gaussian_blur(img_processed, sigma)
    if quality < 100:
        img_processed = CompressionEngine.simulate_jpeg_compression(img_processed, quality)

    image_manager.current_image = img_processed

    return jsonify({
        'success': True,
        'current': img_to_base64(img_processed)
    })


# ============================================================
# API: Terapkan efek langsung (direct effects)
# ============================================================
@app.route('/api/effect', methods=['POST'])
def apply_effect():
    if image_manager.original_image is None:
        return jsonify({'error': 'Belum ada gambar yang dimuat'}), 400

    data = request.get_json()
    effect_type = data.get('effect', '')

    # Simpan state ke history sebelum menerapkan efek
    image_manager.history.save_state(image_manager.current_image)
    img = image_manager.current_image.copy()

    # Pemrosesan berdasarkan tipe efek (sama seperti apply_direct_effect di GUI)
    if effect_type == 'canny':
        img = EdgeEngine.canny(img, 100, 200)
    elif effect_type == 'sobel':
        img = EdgeEngine.sobel(img)
    elif effect_type == 'prewitt':
        img = EdgeEngine.prewitt(img)
    elif effect_type == 'laplacian':
        img = EdgeEngine.laplacian(img)
    elif effect_type == 'erode':
        img = EdgeEngine.morphology_erode(img, ksize=5)
    elif effect_type == 'dilate':
        img = EdgeEngine.morphology_dilate(img, ksize=5)
    elif effect_type == 'grayscale':
        img = ColorEngine.to_grayscale(img)
    elif effect_type == 'split_r':
        r, g, b = ColorEngine.split_channels(image_manager.current_image)
        img = r
    elif effect_type == 'split_g':
        r, g, b = ColorEngine.split_channels(image_manager.current_image)
        img = g
    elif effect_type == 'split_b':
        r, g, b = ColorEngine.split_channels(image_manager.current_image)
        img = b
    elif effect_type == 'otsu':
        img = SegmentationEngine.otsu_threshold(img)
    elif effect_type == 'kmeans':
        k = int(data.get('k', 4))
        img = SegmentationEngine.kmeans_clustering(img, k=k)
    elif effect_type == 'salt_pepper':
        prob = float(data.get('prob', 0.05))
        img = RestorationEngine.add_salt_and_pepper_noise(img, prob=prob)
    elif effect_type == 'median':
        ksize = int(data.get('ksize', 5))
        img = RestorationEngine.apply_median_filter(img, ksize=ksize)
    elif effect_type == 'flip_h':
        img = GeometryEngine.flip(img, mode='h')
    elif effect_type == 'flip_v':
        img = GeometryEngine.flip(img, mode='v')
    elif effect_type == 'threshold':
        t_val = int(data.get('threshold_value', 128))
        img = EdgeEngine.threshold(img, t_val)
    elif effect_type == 'hue_saturation':
        hue_shift = int(data.get('hue_shift', 0))
        sat_scale = float(data.get('sat_scale', 1.0))
        img = ColorEngine.adjust_hue_saturation(img, hue_shift, sat_scale)
    elif effect_type == 'equalize':
        img = EnhancementEngine.histogram_equalization(img)
    elif effect_type == 'sharpen':
        img = EnhancementEngine.sharpen(img)
    elif effect_type == 'robert':
        img = EdgeEngine.robert(img)
    elif effect_type == 'log':
        img = EdgeEngine.laplacian_of_gaussian(img)
    elif effect_type == 'translate':
        tx = int(data.get('tx', 0))
        ty = int(data.get('ty', 0))
        img = GeometryEngine.translate(img, tx, ty)
    elif effect_type == 'resize':
        width = int(data.get('width', img.shape[1]))
        height = int(data.get('height', img.shape[0]))
        img = GeometryEngine.resize_image(img, width, height)
    elif effect_type == 'crop':
        x = int(data.get('x', 0))
        y = int(data.get('y', 0))
        w = int(data.get('width', img.shape[1]))
        h = int(data.get('height', img.shape[0]))
        img = GeometryEngine.crop(img, x, y, w, h)
    elif effect_type == 'rle':
        img = CompressionEngine.simulate_rle(img)
    else:
        return jsonify({'error': f'Efek tidak dikenali: {effect_type}'}), 400

    image_manager.current_image = img
    image_manager.original_image = img.copy()

    return jsonify({
        'success': True,
        'effect': effect_type,
        'current': img_to_base64(img)
    })


# ============================================================
# API: Apply slider effects (lock/commit)
# ============================================================
@app.route('/api/apply', methods=['POST'])
def apply_slider_effects():
    if image_manager.original_image is None:
        return jsonify({'error': 'Belum ada gambar yang dimuat'}), 400

    image_manager.history.save_state(image_manager.original_image)
    image_manager.original_image = image_manager.current_image.copy()

    return jsonify({
        'success': True,
        'message': 'Perubahan slider berhasil dikunci!',
        'original': img_to_base64(master_image),
        'current': img_to_base64(image_manager.current_image)
    })


# ============================================================
# API: Undo
# ============================================================
@app.route('/api/undo', methods=['POST'])
def undo_action():
    if image_manager.current_image is None:
        return jsonify({'error': 'Belum ada gambar yang dimuat'}), 400

    image_manager.undo()
    image_manager.original_image = image_manager.current_image.copy()

    return jsonify({
        'success': True,
        'message': 'Undo berhasil!',
        'original': img_to_base64(master_image),
        'current': img_to_base64(image_manager.current_image)
    })


# ============================================================
# API: Redo
# ============================================================
@app.route('/api/redo', methods=['POST'])
def redo_action():
    if image_manager.current_image is None:
        return jsonify({'error': 'Belum ada gambar yang dimuat'}), 400

    image_manager.redo()
    image_manager.original_image = image_manager.current_image.copy()

    return jsonify({
        'success': True,
        'message': 'Redo berhasil!',
        'original': img_to_base64(master_image),
        'current': img_to_base64(image_manager.current_image)
    })


# ============================================================
# API: Reset ke gambar asli
# ============================================================
@app.route('/api/reset', methods=['POST'])
def reset_all():
    global master_image

    if master_image is None:
        return jsonify({'error': 'Belum ada gambar yang dimuat'}), 400

    if image_manager.current_image is not None:
        image_manager.history.save_state(image_manager.current_image)

    image_manager.original_image = master_image.copy()
    image_manager.current_image = master_image.copy()

    return jsonify({
        'success': True,
        'message': 'Gambar berhasil direset ke asli!',
        'original': img_to_base64(master_image),
        'current': img_to_base64(image_manager.current_image)
    })


# ============================================================
# API: Simpan / Download gambar
# ============================================================
@app.route('/api/save', methods=['POST'])
def save_image():
    if image_manager.current_image is None:
        return jsonify({'error': 'Tidak ada gambar untuk disimpan'}), 400

    data = request.get_json()
    fmt = data.get('format', 'jpg').lower()
    quality = int(data.get('quality', 95))

    # Encode ke buffer
    if fmt == 'png':
        _, buffer = cv2.imencode('.png', image_manager.current_image)
        mimetype = 'image/png'
        ext = 'png'
    elif fmt == 'bmp':
        _, buffer = cv2.imencode('.bmp', image_manager.current_image)
        mimetype = 'image/bmp'
        ext = 'bmp'
    else:
        encode_param = [int(cv2.IMWRITE_JPEG_QUALITY), quality]
        _, buffer = cv2.imencode('.jpg', image_manager.current_image, encode_param)
        mimetype = 'image/jpeg'
        ext = 'jpg'

    # Kirim file sebagai download
    return send_file(
        io.BytesIO(buffer.tobytes()),
        mimetype=mimetype,
        as_attachment=True,
        download_name=f'mini_photoshop_output.{ext}'
    )


# ============================================================
# API: Histogram data
# ============================================================
@app.route('/api/histogram')
def get_histogram():
    if image_manager.current_image is None:
        return jsonify({'error': 'Belum ada gambar yang dimuat'}), 400

    current = image_manager.current_image
    result = {}

    # Histogram untuk gambar saat ini
    if len(current.shape) == 2:
        # Grayscale
        hist = HistogramAnalyzer.calc_grayscale_hist(current)
        result['type'] = 'grayscale'
        result['gray'] = hist.flatten().tolist()
    else:
        # BGR
        hist_b, hist_g, hist_r = HistogramAnalyzer.calc_rgb_hist(current)
        result['type'] = 'rgb'
        result['red'] = hist_r.flatten().tolist()
        result['green'] = hist_g.flatten().tolist()
        result['blue'] = hist_b.flatten().tolist()

    # Histogram untuk gambar original (master)
    if master_image is not None:
        if len(master_image.shape) == 2:
            hist_orig = HistogramAnalyzer.calc_grayscale_hist(master_image)
            result['original_type'] = 'grayscale'
            result['original_gray'] = hist_orig.flatten().tolist()
        else:
            hb, hg, hr = HistogramAnalyzer.calc_rgb_hist(master_image)
            result['original_type'] = 'rgb'
            result['original_red'] = hr.flatten().tolist()
            result['original_green'] = hg.flatten().tolist()
            result['original_blue'] = hb.flatten().tolist()

    return jsonify(result)


# ============================================================
# API: Load model CNN
# ============================================================
@app.route('/api/cnn/load', methods=['POST'])
def load_cnn_model():
    success, message = cnn.load_model()
    return jsonify({
        'success': success,
        'message': message
    })


# ============================================================
# API: Prediksi objek CNN
# ============================================================
@app.route('/api/cnn/predict', methods=['POST'])
def predict_image():
    if image_manager.current_image is None:
        return jsonify({'error': 'Buka gambar terlebih dahulu!'}), 400

    result = cnn.predict(image_manager.current_image)

    if 'error' in result:
        return jsonify({'error': result['error']}), 400

    return jsonify({
        'success': True,
        'label': result['label'],
        'confidence': round(float(result['confidence']), 2),
        'top_predictions': result.get('top_predictions', [])
    })


# ============================================================
# API: Ambil preview gambar saat ini
# ============================================================
@app.route('/api/preview')
def get_preview():
    return jsonify({
        'has_image': image_manager.current_image is not None,
        'original': img_to_base64(master_image) if master_image is not None else None,
        'current': img_to_base64(image_manager.current_image) if image_manager.current_image is not None else None
    })


# ============================================================
# Main Entry Point
# ============================================================
if __name__ == '__main__':
    print("=" * 55)
    print("  Mini Photoshop Web - Starting Server...")
    print("  Buka browser di: http://localhost:5000")
    print("=" * 55)
    app.run(debug=True, host='0.0.0.0', port=5000)
