/**
 * Mini Photoshop Web - Frontend Application Logic
 * Handles all UI interactions, API calls, and real-time preview
 */

// ============================================================
// State Management
// ============================================================
const AppState = {
    hasImage: false,
    isProcessing: false,
    sliders: {
        brightness: 0,
        contrast: 1.0,
        rotation: 0,
        blur: 0.0,
        jpeg_quality: 100
    },
    saveFormat: 'jpg',
    activeMenu: null,
    sliderDebounceTimer: null
};

// ============================================================
// DOM References
// ============================================================
const DOM = {};

function initDOM() {
    DOM.originalImg = document.getElementById('original-image');
    DOM.currentImg = document.getElementById('current-image');
    DOM.originalPlaceholder = document.getElementById('original-placeholder');
    DOM.currentPlaceholder = document.getElementById('current-placeholder');
    DOM.aiStatus = document.getElementById('ai-status');
    DOM.statusText = document.getElementById('status-text');
    DOM.statusDot = document.getElementById('status-dot');
    DOM.imageDimensions = document.getElementById('image-dimensions');
    DOM.dropOverlay = document.getElementById('drop-overlay');
    DOM.loadingOverlay = document.getElementById('loading-overlay');
    DOM.loadingText = document.getElementById('loading-text');
    DOM.toastContainer = document.getElementById('toast-container');
    DOM.fileInput = document.getElementById('file-input');

    // Sliders
    DOM.brightnessSlider = document.getElementById('slider-brightness');
    DOM.contrastSlider = document.getElementById('slider-contrast');
    DOM.rotationSlider = document.getElementById('slider-rotation');
    DOM.blurSlider = document.getElementById('slider-blur');
    DOM.jpegSlider = document.getElementById('slider-jpeg');

    // Value displays
    DOM.brightnessVal = document.getElementById('val-brightness');
    DOM.contrastVal = document.getElementById('val-contrast');
    DOM.rotationVal = document.getElementById('val-rotation');
    DOM.blurVal = document.getElementById('val-blur');
    DOM.jpegVal = document.getElementById('val-jpeg');
}

// ============================================================
// Initialization
// ============================================================
document.addEventListener('DOMContentLoaded', () => {
    initDOM();
    setupSliders();
    setupDragDrop();
    setupKeyboardShortcuts();
    setupMenus();
    loadSampleList();
});

// ============================================================
// Menu System
// ============================================================
function setupMenus() {
    // Close menus when clicking outside
    document.addEventListener('click', (e) => {
        if (!e.target.closest('.menu-group')) {
            closeAllMenus();
        }
    });

    // Menu button toggle
    document.querySelectorAll('.menu-btn').forEach(btn => {
        btn.addEventListener('click', (e) => {
            e.stopPropagation();
            const group = btn.closest('.menu-group');
            const dropdown = group.querySelector('.menu-dropdown');
            const isOpen = dropdown.classList.contains('show');

            closeAllMenus();

            if (!isOpen) {
                dropdown.classList.add('show');
                btn.classList.add('active');
            }
        });
    });

    // Menu items click
    document.querySelectorAll('.menu-item').forEach(item => {
        item.addEventListener('click', () => {
            closeAllMenus();
        });
    });
}

function closeAllMenus() {
    document.querySelectorAll('.menu-dropdown').forEach(d => d.classList.remove('show'));
    document.querySelectorAll('.menu-btn').forEach(b => b.classList.remove('active'));
}

// ============================================================
// Slider System
// ============================================================
function setupSliders() {
    const sliderConfig = [
        { el: 'slider-brightness', val: 'val-brightness', key: 'brightness', fixed: 0 },
        { el: 'slider-contrast', val: 'val-contrast', key: 'contrast', fixed: 2 },
        { el: 'slider-rotation', val: 'val-rotation', key: 'rotation', fixed: 0, suffix: '°' },
        { el: 'slider-blur', val: 'val-blur', key: 'blur', fixed: 1 },
        { el: 'slider-jpeg', val: 'val-jpeg', key: 'jpeg_quality', fixed: 0, suffix: '%' },
    ];

    sliderConfig.forEach(cfg => {
        const slider = document.getElementById(cfg.el);
        const display = document.getElementById(cfg.val);

        slider.addEventListener('input', () => {
            const val = parseFloat(slider.value);
            AppState.sliders[cfg.key] = val;
            display.textContent = val.toFixed(cfg.fixed) + (cfg.suffix || '');
            debouncedSliderUpdate();
        });
    });
}

function debouncedSliderUpdate() {
    clearTimeout(AppState.sliderDebounceTimer);
    AppState.sliderDebounceTimer = setTimeout(() => {
        applySliderAdjust();
    }, 80);
}

async function applySliderAdjust() {
    if (!AppState.hasImage || AppState.isProcessing) return;

    try {
        const resp = await fetch('/api/adjust', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(AppState.sliders)
        });

        const data = await resp.json();
        if (data.success) {
            updateCurrentPreview(data.current);
        }
    } catch (err) {
        console.error('Slider adjust error:', err);
    }
}

function resetSliders() {
    AppState.sliders = {
        brightness: 0,
        contrast: 1.0,
        rotation: 0,
        blur: 0.0,
        jpeg_quality: 100
    };

    DOM.brightnessSlider.value = 0;
    DOM.contrastSlider.value = 1.0;
    DOM.rotationSlider.value = 0;
    DOM.blurSlider.value = 0;
    DOM.jpegSlider.value = 100;

    DOM.brightnessVal.textContent = '0';
    DOM.contrastVal.textContent = '1.00';
    DOM.rotationVal.textContent = '0°';
    DOM.blurVal.textContent = '0.0';
    DOM.jpegVal.textContent = '100%';
}

// ============================================================
// File Upload & Sample Loading
// ============================================================
function triggerFileUpload() {
    DOM.fileInput.click();
}

function handleFileSelect(event) {
    const file = event.target.files[0];
    if (file) uploadFile(file);
}

async function uploadFile(file) {
    if (!file.type.startsWith('image/')) {
        showToast('Format file tidak didukung. Gunakan JPG, PNG, atau BMP.', 'error');
        return;
    }

    showLoading('Memuat gambar...');

    const formData = new FormData();
    formData.append('file', file);

    try {
        const resp = await fetch('/api/upload', {
            method: 'POST',
            body: formData
        });

        const data = await resp.json();
        if (data.success) {
            onImageLoaded(data);
            showToast(data.message, 'success');
        } else {
            showToast(data.error, 'error');
        }
    } catch (err) {
        showToast('Gagal mengunggah gambar: ' + err.message, 'error');
    } finally {
        hideLoading();
        DOM.fileInput.value = '';
    }
}

async function loadSample(filename) {
    showLoading(`Memuat ${filename}...`);
    closeSampleModal();

    try {
        const resp = await fetch(`/api/sample/${filename}`);
        const data = await resp.json();

        if (data.success) {
            onImageLoaded(data);
            showToast(data.message, 'success');
        } else {
            showToast(data.error, 'error');
        }
    } catch (err) {
        showToast('Gagal memuat gambar sampel: ' + err.message, 'error');
    } finally {
        hideLoading();
    }
}

function onImageLoaded(data) {
    AppState.hasImage = true;
    resetSliders();
    updateAIStatus('AI Predictor Status: Idling');

    // Show images, hide placeholders
    DOM.originalImg.src = 'data:image/png;base64,' + data.original;
    DOM.currentImg.src = 'data:image/png;base64,' + data.current;

    DOM.originalImg.classList.remove('hidden');
    DOM.currentImg.classList.remove('hidden');
    DOM.originalPlaceholder.classList.add('hidden');
    DOM.currentPlaceholder.classList.add('hidden');

    // Update status bar
    if (data.width && data.height) {
        DOM.imageDimensions.textContent = `${data.width} × ${data.height}px`;
    }
    DOM.statusDot.classList.remove('inactive');
    DOM.statusText.textContent = 'Gambar dimuat';
}

function updateCurrentPreview(base64Data) {
    DOM.currentImg.src = 'data:image/png;base64,' + base64Data;
    DOM.currentImg.classList.remove('hidden');
    DOM.currentPlaceholder.classList.add('hidden');
}

function updateBothPreviews(origData, currData) {
    if (origData) {
        DOM.originalImg.src = 'data:image/png;base64,' + origData;
    }
    if (currData) {
        DOM.currentImg.src = 'data:image/png;base64,' + currData;
    }
}

// ============================================================
// Effects & Operations
// ============================================================
async function applyEffect(effectType, params = {}) {
    if (!AppState.hasImage) {
        showToast('Silakan muat gambar terlebih dahulu!', 'error');
        return;
    }

    showLoading('Menerapkan efek...');

    try {
        const body = { effect: effectType, ...params };
        const resp = await fetch('/api/effect', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify(body)
        });

        const data = await resp.json();
        if (data.success) {
            updateCurrentPreview(data.current);
            resetSliders();
            showToast(`Efek "${effectType}" berhasil diterapkan!`, 'success');
        } else {
            showToast(data.error, 'error');
        }
    } catch (err) {
        showToast('Gagal menerapkan efek: ' + err.message, 'error');
    } finally {
        hideLoading();
    }
}

// ============================================================
// Action Buttons
// ============================================================
async function applyChanges() {
    if (!AppState.hasImage) {
        showToast('Silakan muat gambar terlebih dahulu!', 'error');
        return;
    }

    try {
        const resp = await fetch('/api/apply', { method: 'POST' });
        const data = await resp.json();

        if (data.success) {
            updateBothPreviews(data.original, data.current);
            resetSliders();
            showToast('Perubahan berhasil dikunci! ✔', 'success');
        } else {
            showToast(data.error, 'error');
        }
    } catch (err) {
        showToast('Error: ' + err.message, 'error');
    }
}

async function resetCurrentSliders() {
    if (!AppState.hasImage) return;
    resetSliders();
    await applySliderAdjust();
    showToast('Slider direset ke nilai default', 'info');
}

async function undoAction() {
    if (!AppState.hasImage) return;
    try {
        const resp = await fetch('/api/undo', { method: 'POST' });
        const data = await resp.json();
        if (data.success) {
            updateBothPreviews(data.original, data.current);
            resetSliders();
            showToast('Undo berhasil ⏪', 'info');
        }
    } catch (err) {
        showToast('Undo gagal', 'error');
    }
}

async function redoAction() {
    if (!AppState.hasImage) return;
    try {
        const resp = await fetch('/api/redo', { method: 'POST' });
        const data = await resp.json();
        if (data.success) {
            updateBothPreviews(data.original, data.current);
            resetSliders();
            showToast('Redo berhasil ⏩', 'info');
        }
    } catch (err) {
        showToast('Redo gagal', 'error');
    }
}

async function resetAll() {
    if (!AppState.hasImage) return;
    try {
        const resp = await fetch('/api/reset', { method: 'POST' });
        const data = await resp.json();
        if (data.success) {
            updateBothPreviews(data.original, data.current);
            resetSliders();
            updateAIStatus('AI Predictor Status: Idling');
            showToast('Gambar berhasil direset ke asli! 🔄', 'success');
        }
    } catch (err) {
        showToast('Reset gagal', 'error');
    }
}

// ============================================================
// Save / Download
// ============================================================
function openSaveModal() {
    if (!AppState.hasImage) {
        showToast('Tidak ada gambar untuk disimpan!', 'error');
        return;
    }
    document.getElementById('save-modal').classList.add('show');
}

function closeSaveModal() {
    document.getElementById('save-modal').classList.remove('show');
}

function selectFormat(fmt) {
    AppState.saveFormat = fmt;
    document.querySelectorAll('.format-btn').forEach(b => b.classList.remove('selected'));
    document.querySelector(`[data-format="${fmt}"]`).classList.add('selected');

    // Show/hide quality slider for JPEG
    const qualityGroup = document.getElementById('save-quality-group');
    qualityGroup.style.display = fmt === 'jpg' ? 'block' : 'none';
}

async function downloadImage() {
    showLoading('Menyiapkan file...');
    closeSaveModal();

    try {
        const quality = parseInt(document.getElementById('save-quality-slider').value);
        const resp = await fetch('/api/save', {
            method: 'POST',
            headers: { 'Content-Type': 'application/json' },
            body: JSON.stringify({
                format: AppState.saveFormat,
                quality: quality
            })
        });

        if (resp.ok) {
            const blob = await resp.blob();
            const url = URL.createObjectURL(blob);
            const a = document.createElement('a');
            a.href = url;
            a.download = `mini_photoshop_output.${AppState.saveFormat}`;
            document.body.appendChild(a);
            a.click();
            document.body.removeChild(a);
            URL.revokeObjectURL(url);
            showToast('Gambar berhasil diunduh! 💾', 'success');
        } else {
            const data = await resp.json();
            showToast(data.error || 'Gagal menyimpan', 'error');
        }
    } catch (err) {
        showToast('Gagal mengunduh gambar: ' + err.message, 'error');
    } finally {
        hideLoading();
    }
}

// ============================================================
// Histogram
// ============================================================
async function showHistogram() {
    if (!AppState.hasImage) {
        showToast('Silakan muat gambar terlebih dahulu!', 'error');
        return;
    }

    showLoading('Menghitung histogram...');

    try {
        const resp = await fetch('/api/histogram');
        const data = await resp.json();

        if (data.error) {
            showToast(data.error, 'error');
            return;
        }

        document.getElementById('histogram-modal').classList.add('show');
        renderHistograms(data);
    } catch (err) {
        showToast('Gagal memuat histogram: ' + err.message, 'error');
    } finally {
        hideLoading();
    }
}

function closeHistogramModal() {
    document.getElementById('histogram-modal').classList.remove('show');
}

function renderHistograms(data) {
    const labels = Array.from({ length: 256 }, (_, i) => i);

    // Original histogram
    renderChart('chart-original', data, labels, true);

    // Current histogram
    renderChart('chart-current', data, labels, false);
}

function renderChart(canvasId, data, labels, isOriginal) {
    const canvas = document.getElementById(canvasId);
    const ctx = canvas.getContext('2d');

    // Destroy existing chart if any
    if (canvas._chartInstance) {
        canvas._chartInstance.destroy();
    }

    let datasets = [];
    const prefix = isOriginal ? 'original_' : '';
    const type = data[prefix + 'type'] || data['type'];

    if (type === 'grayscale') {
        const key = isOriginal ? 'original_gray' : 'gray';
        datasets.push({
            label: 'Grayscale',
            data: data[key] || [],
            borderColor: '#aaa',
            backgroundColor: 'rgba(170, 170, 170, 0.2)',
            borderWidth: 1,
            pointRadius: 0,
            fill: true
        });
    } else {
        const rKey = isOriginal ? 'original_red' : 'red';
        const gKey = isOriginal ? 'original_green' : 'green';
        const bKey = isOriginal ? 'original_blue' : 'blue';

        datasets.push({
            label: 'Red',
            data: data[rKey] || [],
            borderColor: '#ff5252',
            backgroundColor: 'rgba(255, 82, 82, 0.1)',
            borderWidth: 1,
            pointRadius: 0,
            fill: true
        });
        datasets.push({
            label: 'Green',
            data: data[gKey] || [],
            borderColor: '#00e676',
            backgroundColor: 'rgba(0, 230, 118, 0.1)',
            borderWidth: 1,
            pointRadius: 0,
            fill: true
        });
        datasets.push({
            label: 'Blue',
            data: data[bKey] || [],
            borderColor: '#448aff',
            backgroundColor: 'rgba(68, 138, 255, 0.1)',
            borderWidth: 1,
            pointRadius: 0,
            fill: true
        });
    }

    canvas._chartInstance = new Chart(ctx, {
        type: 'line',
        data: { labels, datasets },
        options: {
            responsive: true,
            maintainAspectRatio: false,
            animation: { duration: 500 },
            scales: {
                x: {
                    display: true,
                    title: { display: true, text: 'Intensitas (0-255)', color: '#6a6a82', font: { size: 10 } },
                    ticks: { color: '#6a6a82', maxTicksLimit: 10, font: { size: 9 } },
                    grid: { color: 'rgba(42, 42, 58, 0.4)' }
                },
                y: {
                    display: true,
                    title: { display: true, text: 'Jumlah Piksel', color: '#6a6a82', font: { size: 10 } },
                    ticks: { color: '#6a6a82', font: { size: 9 } },
                    grid: { color: 'rgba(42, 42, 58, 0.4)' }
                }
            },
            plugins: {
                legend: {
                    labels: { color: '#a0a0b8', font: { size: 11 }, usePointStyle: true, pointStyle: 'line' }
                }
            }
        }
    });
}

// ============================================================
// CNN / AI Functions
// ============================================================
function updateAIStatus(text, hasResult = false) {
    DOM.aiStatus.textContent = text;
    DOM.aiStatus.classList.toggle('has-result', hasResult);
}

async function loadCNNModel() {
    showLoading('Memuat model CNN...');

    try {
        const resp = await fetch('/api/cnn/load', { method: 'POST' });
        const data = await resp.json();

        if (data.success) {
            updateAIStatus('✅ Model CNN berhasil dimuat!', true);
            showToast(data.message, 'success');
        } else {
            updateAIStatus('❌ ' + data.message);
            showToast(data.message, 'error');
        }
    } catch (err) {
        showToast('Gagal memuat model CNN: ' + err.message, 'error');
    } finally {
        hideLoading();
    }
}

async function predictImage() {
    if (!AppState.hasImage) {
        showToast('Buka gambar terlebih dahulu!', 'error');
        return;
    }

    showLoading('Menjalankan prediksi AI...');

    try {
        const resp = await fetch('/api/cnn/predict', { method: 'POST' });
        const data = await resp.json();

        if (data.success) {
            updateAIStatus(`🎯 Prediksi: ${data.label}\n📊 Confidence: ${data.confidence}%`, true);
            showToast(`Prediksi: ${data.label} (${data.confidence}%)`, 'success');
        } else {
            showToast(data.error, 'error');
            updateAIStatus('❌ ' + data.error);
        }
    } catch (err) {
        showToast('Prediksi gagal: ' + err.message, 'error');
    } finally {
        hideLoading();
    }
}

// ============================================================
// Sample Image Browser
// ============================================================
async function loadSampleList() {
    try {
        const resp = await fetch('/api/samples');
        const data = await resp.json();
        const grid = document.getElementById('sample-grid');
        grid.innerHTML = '';

        data.samples.forEach(filename => {
            const card = document.createElement('div');
            card.className = 'sample-card';
            card.onclick = () => loadSample(filename);

            const name = filename.replace(/\.[^/.]+$/, '');

            card.innerHTML = `
                <img src="/api/sample/${filename}?thumb=1" alt="${name}" 
                     onerror="this.style.display='none'" loading="lazy">
                <div class="sample-name">${name}</div>
            `;
            grid.appendChild(card);
        });
    } catch (err) {
        console.error('Failed to load samples:', err);
    }
}

function openSampleModal() {
    document.getElementById('sample-modal').classList.add('show');
}

function closeSampleModal() {
    document.getElementById('sample-modal').classList.remove('show');
}

// ============================================================
// Drag & Drop
// ============================================================
function setupDragDrop() {
    let dragCounter = 0;

    document.addEventListener('dragenter', (e) => {
        e.preventDefault();
        dragCounter++;
        DOM.dropOverlay.classList.add('active');
    });

    document.addEventListener('dragleave', (e) => {
        e.preventDefault();
        dragCounter--;
        if (dragCounter <= 0) {
            dragCounter = 0;
            DOM.dropOverlay.classList.remove('active');
        }
    });

    document.addEventListener('dragover', (e) => {
        e.preventDefault();
    });

    document.addEventListener('drop', (e) => {
        e.preventDefault();
        dragCounter = 0;
        DOM.dropOverlay.classList.remove('active');

        const files = e.dataTransfer.files;
        if (files.length > 0) {
            uploadFile(files[0]);
        }
    });
}

// ============================================================
// Keyboard Shortcuts
// ============================================================
function setupKeyboardShortcuts() {
    document.addEventListener('keydown', (e) => {
        // Ctrl+Z = Undo
        if (e.ctrlKey && e.key === 'z') {
            e.preventDefault();
            undoAction();
        }
        // Ctrl+Y = Redo
        if (e.ctrlKey && e.key === 'y') {
            e.preventDefault();
            redoAction();
        }
        // Ctrl+O = Open file
        if (e.ctrlKey && e.key === 'o') {
            e.preventDefault();
            triggerFileUpload();
        }
        // Ctrl+S = Save
        if (e.ctrlKey && e.key === 's') {
            e.preventDefault();
            openSaveModal();
        }
        // Escape = Close modals
        if (e.key === 'Escape') {
            closeAllMenus();
            closeSaveModal();
            closeHistogramModal();
            closeSampleModal();
        }
    });
}

// ============================================================
// Toast Notification System
// ============================================================
function showToast(message, type = 'info') {
    const icons = {
        success: '✅',
        error: '❌',
        info: 'ℹ️'
    };

    const toast = document.createElement('div');
    toast.className = `toast ${type}`;
    toast.innerHTML = `
        <span class="toast-icon">${icons[type]}</span>
        <span>${message}</span>
    `;

    DOM.toastContainer.appendChild(toast);

    // Auto-remove after 3.5s
    setTimeout(() => {
        toast.classList.add('removing');
        setTimeout(() => toast.remove(), 250);
    }, 3500);
}

// ============================================================
// Loading Overlay
// ============================================================
function showLoading(text = 'Memproses...') {
    AppState.isProcessing = true;
    DOM.loadingText.textContent = text;
    DOM.loadingOverlay.classList.add('active');
}

function hideLoading() {
    AppState.isProcessing = false;
    DOM.loadingOverlay.classList.remove('active');
}

// ============================================================
// Geometry & Cropper Functions
// ============================================================
let cropper = null;
let currentGeometryAction = '';

function openGeometryModal(action) {
    if (!AppState.hasImage) {
        showToast('Buka gambar terlebih dahulu!', 'error');
        return;
    }
    currentGeometryAction = action;
    document.getElementById('geometry-title').innerText = action === 'translate' ? '📐 Translasi (Geser)' : '📏 Resize (Skala)';
    document.getElementById('translate-inputs').classList.toggle('hidden', action !== 'translate');
    document.getElementById('resize-inputs').classList.toggle('hidden', action !== 'resize');
    document.getElementById('geometry-modal').classList.add('show');
}

function closeGeometryModal() {
    document.getElementById('geometry-modal').classList.remove('show');
}

function applyGeometry() {
    closeGeometryModal();
    if (currentGeometryAction === 'translate') {
        const tx = parseInt(document.getElementById('input-tx').value) || 0;
        const ty = parseInt(document.getElementById('input-ty').value) || 0;
        applyEffect('translate', { tx, ty });
    } else if (currentGeometryAction === 'resize') {
        const width = parseInt(document.getElementById('input-w').value) || 800;
        const height = parseInt(document.getElementById('input-h').value) || 600;
        applyEffect('resize', { width, height });
    }
}

function toggleCropMode() {
    if (!AppState.hasImage) {
        showToast('Buka gambar terlebih dahulu!', 'error');
        return;
    }
    
    if (cropper) {
        cancelCrop();
        return;
    }

    const image = document.getElementById('current-image');
    
    cropper = new Cropper(image, {
        viewMode: 1,
        dragMode: 'crop',
        autoCropArea: 0.8,
        restore: false,
        guides: true,
        center: true,
        highlight: false,
        cropBoxMovable: true,
        cropBoxResizable: true,
        toggleDragModeOnDblclick: false,
    });
    
    document.getElementById('crop-actions').classList.remove('hidden');
    showToast('Mode Crop Aktif: Drag area yang ingin dipotong.', 'info');
}

function cancelCrop() {
    if (cropper) {
        cropper.destroy();
        cropper = null;
    }
    document.getElementById('crop-actions').classList.add('hidden');
}

function applyCrop() {
    if (!cropper) return;
    const cropData = cropper.getData(true);
    cancelCrop();
    applyEffect('crop', {
        x: cropData.x,
        y: cropData.y,
        width: cropData.width,
        height: cropData.height
    });
}
