/**
 * Controlador del Visor Interactivo (solo video):
 * - Preview de Video mediante GIFs incluidos por preset y duración
 * - Compresión inteligente de imágenes subidas en cliente
 */
(function (global) {
    'use strict';

    const StudioAI = (global.StudioAI = global.StudioAI || {});

    let videoPreviewToken = 0;
    let videoPreviewActive = false;

    /**
     * Comprime y redimensiona imágenes grandes en el cliente a máx 1536px
     * para reducir el peso de subida a Modal de ~10MB a ~250KB sin pérdida visual.
     */
    function compressAndResizeImage(dataUrl, maxDimension = 1536) {
        return new Promise((resolve) => {
            const img = new Image();
            img.onload = function () {
                let width = img.naturalWidth || 768;
                let height = img.naturalHeight || 768;

                if (width > maxDimension || height > maxDimension) {
                    if (width >= height) {
                        height = Math.round((height * maxDimension) / width);
                        width = maxDimension;
                    } else {
                        width = Math.round((width * maxDimension) / height);
                        height = maxDimension;
                    }
                }

                width = Math.max(256, Math.round(width / 8) * 8);
                height = Math.max(256, Math.round(height / 8) * 8);

                const canvas = document.createElement('canvas');
                canvas.width = width;
                canvas.height = height;
                const ctx = canvas.getContext('2d');
                ctx.drawImage(img, 0, 0, width, height);

                const optimizedDataUrl = canvas.toDataURL('image/jpeg', 0.92);
                resolve({
                    dataUrl: optimizedDataUrl,
                    width,
                    height
                });
            };
            img.onerror = function () {
                resolve({
                    dataUrl,
                    width: 768,
                    height: 768
                });
            };
            img.src = dataUrl;
        });
    }

    function setVideoPauseEnabled(enabled) {
        const pauseBtn = document.getElementById('pauseBtn');
        if (!pauseBtn) return;
        pauseBtn.disabled = !enabled;
        pauseBtn.classList.toggle('opacity-50', !enabled);
        pauseBtn.classList.toggle('cursor-not-allowed', !enabled);
    }

    function updateVideoPresetPreview(preset, durationSeconds) {
        const previewEl = document.getElementById('videoPresetPreview');
        const canvas = document.getElementById('videoDemoCanvas');
        if (!previewEl || !canvas) return;

        videoPreviewToken += 1;
        const token = videoPreviewToken;
        videoPreviewActive = false;
        previewEl.onload = null;
        previewEl.onerror = null;
        previewEl.classList.add('hidden');
        previewEl.removeAttribute('src');
        canvas.classList.remove('hidden');
        setVideoPauseEnabled(false);

        const link = preset && preset.previewLink;
        if (!link) return;

        previewEl.onload = function () {
            if (token !== videoPreviewToken) return;
            videoPreviewActive = true;
            previewEl.classList.remove('hidden');
            canvas.classList.add('hidden');
            setVideoPauseEnabled(false);
        };
        previewEl.src = link;
    }

    function stopVideoDemoCanvas() {
        videoPreviewToken += 1;
        videoPreviewActive = false;
        const previewEl = document.getElementById('videoPresetPreview');
        const canvas = document.getElementById('videoDemoCanvas');
        if (previewEl) {
            previewEl.onload = null;
            previewEl.onerror = null;
            previewEl.classList.add('hidden');
            previewEl.removeAttribute('src');
        }
        if (canvas) {
            canvas.classList.remove('hidden');
        }
        setVideoPauseEnabled(false);
    }

    function drawVideoPreviewFallback(canvas, preset, durationSeconds) {
        const ctx = canvas.getContext('2d');
        const gradient = ctx.createLinearGradient(0, 0, 640, 360);
        gradient.addColorStop(0, '#020617');
        gradient.addColorStop(1, `${preset.themeColor}33`);
        ctx.fillStyle = gradient;
        ctx.fillRect(0, 0, canvas.width, canvas.height);

        ctx.strokeStyle = `${preset.themeColor}88`;
        ctx.lineWidth = 2;
        ctx.strokeRect(190, 88, 260, 184);

        ctx.fillStyle = '#ffffff';
        ctx.font = '700 18px Inter, system-ui, sans-serif';
        ctx.textAlign = 'center';
        ctx.fillText('Vista previa del preset', 320, 152);
        ctx.fillStyle = '#cbd5e1';
        ctx.font = '500 13px Inter, system-ui, sans-serif';
        ctx.fillText(
            preset.previewLink
                ? 'Pulsa "🎬 Ejemplo real" para ver una muestra'
                : 'La animación real se genera con tu foto',
            320,
            182
        );
        ctx.fillStyle = '#64748b';
        ctx.font = '11px Inter, system-ui, sans-serif';
        ctx.fillText(
            `El resultado aparecerá aquí en ${durationSeconds} seg de video`,
            320,
            207
        );
    }

    function startVideoDemoCanvas(preset, videoDurationSeconds) {
        const canvas = document.getElementById('videoDemoCanvas');
        if (!canvas) return;
        canvas.width = 640;
        canvas.height = 360;

        const fallbackVideoPreset = StudioAI.Config.PRESETS.find(
            (p) => p.category === 'video'
        );
        const activePreset =
            preset && preset.category === 'video' ? preset : fallbackVideoPreset;
        const resultVideo = document.getElementById('resultVideo');
        if (resultVideo) {
            resultVideo.pause();
            resultVideo.classList.add('hidden');
        }

        const labelEl = document.getElementById('videoDemoLabel');
        const infoEl = document.getElementById('videoPresetInfo');
        const sampleLink = document.getElementById('presetSampleLink');
        if (labelEl) {
            labelEl.textContent = `Demo Wan 2.1: ${activePreset.name} (${videoDurationSeconds}s)`;
        }
        if (infoEl) {
            infoEl.textContent = `${activePreset.afterDesc} • ${videoDurationSeconds} seg`;
        }
        if (sampleLink) {
            if (activePreset.previewLink) {
                sampleLink.href = activePreset.previewLink;
                sampleLink.classList.remove('hidden');
            } else {
                sampleLink.classList.add('hidden');
                sampleLink.removeAttribute('href');
            }
        }

        stopVideoDemoCanvas();
        drawVideoPreviewFallback(canvas, activePreset, videoDurationSeconds);
        updateVideoPresetPreview(activePreset, videoDurationSeconds);
    }

    function toggleVideoPause() {
        return true;
    }

    StudioAI.Viewer = {
        compressAndResizeImage,
        startVideoDemoCanvas,
        stopVideoDemoCanvas,
        toggleVideoPause
    };
})(window);
