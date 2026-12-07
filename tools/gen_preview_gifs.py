#!/usr/bin/env python3
"""Genera GIFs de vista previa para los presets de video usando el backend
de Modal (job submit + polling) y los guarda en
assets/presets/video/<preset_id>/preview-5s.gif

Uso:
    python3 tools/gen_preview_gifs.py              # genera la lista PRESETS
    python3 tools/gen_preview_gifs.py vid-loop     # solo ese preset

Requiere: pip install imageio-ffmpeg (ffmpeg estático, sin brew).
"""

import base64
import json
import os
import subprocess
import sys
import tempfile
import time
import urllib.request

import imageio_ffmpeg

API = os.environ.get(
    "STUDIO_API",
    "https://leoonardo170--estudio-ia-serverless-api.us-east.modal.run",
)
ROOT = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
IMG_PATH = os.environ.get(
    "GEN_IMG", os.path.join(ROOT, "pruebas", "reference.JPG")
)
# Los GIFs van a pruebas/ (gitignored) para subirlos a Drive y enlazarlos
# mediante el campo previewLink de cada preset en js/presets.js
OUT_BASE = os.path.join(ROOT, "pruebas", "preview_gifs")

WAN_NEGATIVE = (
    "lowres, blurry, overexposed, worst quality, low quality, deformed, "
    "distorted anatomy, morphing face, changing identity, extra limbs, "
    "extra fingers, repetitive motion, looping animation, identical "
    "repeated frames, frozen, motionless, sudden scene change, camera "
    "zoom, camera pan, moving background, watermark, text"
)

# (preset_id, lora_id, prompt) — prompts copiados de js/presets.js
PRESETS = [
    ("vid-breathing", "str1p",
     "str1p. The woman starts fully clothed, looks at the camera, slides "
     "her top down past her shoulders and chest instead of pulling it "
     "over her head, the fabric moving away from her face and never "
     "covering it, revealing her bare breasts. She finishes topless, "
     "keeping her exact original facial expression throughout. She "
     "stays turned toward the camera the whole time, keeping the same "
     "body orientation as the original photo, and ends in a pose very "
     "close to her original position. Sexy video, uncensored, static "
     "camera, no camera movement. str1p"),
    ("vid-camera", "tittydrop",
     "tittydrop. The woman slides the straps of her top off her "
     "shoulders and pulls the top down past her chest, letting her bare "
     "breasts drop out naturally with realistic bounce and physics, "
     "then keeps pulling the top down to her waist, ending completely "
     "topless with her breasts fully bare and no fabric covering her "
     "chest. She keeps her exact original facial expression throughout, "
     "stays turned toward the camera the whole time and ends in a pose "
     "very close to her original position. Static camera, no zoom, "
     "realistic skin texture, uncensored. tittydrop"),
    ("vid-wind", "bounce",
     "bounce. A nude woman moves naturally and relaxed, gently shifting "
     "her hips with subtle realistic soft-body physics, keeping her "
     "exact original facial expression, static camera, locked tripod "
     "shot, realistic skin detail, uncensored. bounce"),
    ("vid-loop", "boob_grab",
     "boob_grab. A pretty woman stays turned toward the camera "
     "throughout, keeping the same body orientation as the original "
     "photo, never turning her back. She slowly and sensually caresses "
     "her bare breasts, teasing gentle squeezing motions, biting her "
     "lower lip with half-closed eyes, keeping her original face "
     "identity and expression, seductive slow motion, ending in a pose "
     "very close to her original position by the last frame, static "
     "camera, no camera movement, realistic skin pores and lighting, "
     "uncensored. boob_grab"),
    ("vid-before-after", "before_after",
     "before and after transformation, person wears casual clothes. The "
     "woman starts fully clothed, then transforms to completely nude in "
     "the exact same pose and background, bare breasts and vulva "
     "visible keeping her exact original facial expression. She stays "
     "turned toward the camera the whole time and ends in a pose very "
     "close to her original position. Static camera, no zoom."),
    ("vid-outfit-change", "outfit_change",
     "The woman is posing for the camera in her outfit, then a sudden "
     "outfit change into sexy black lace lingerie, she keeps posing and "
     "smiling naturally. She stays turned toward the camera the whole "
     "time and ends in a pose very close to her original position. "
     "Static camera, no zoom."),
    ("vid-jelly-hips", "jelly_hips",
     "The woman standing and swaying her hips side to side with soft "
     "body jiggle physics, seductive slow dance, bare skin moving "
     "naturally. Static camera, no zoom."),
    ("vid-walk-back", "walking_back",
     "The woman turns around and walks away from the camera showing her "
     "back, natural walking motion, hips swaying. Static camera, no "
     "zoom."),
    ("vid-kiss-you", "kiss_you",
     "The woman leans toward the camera and kisses the lens, blowing a "
     "kiss, lips close-up. Static camera, no zoom."),
]


def http_json(url, payload=None, timeout=30):
    data = json.dumps(payload).encode() if payload is not None else None
    req = urllib.request.Request(
        url,
        data=data,
        headers={
            "Content-Type": "application/json",
            "Bypass-Tunnel-Reminder": "true",
        },
        method="POST" if data else "GET",
    )
    with urllib.request.urlopen(req, timeout=timeout) as res:
        return json.loads(res.read().decode())


def submit_job(b64img, lora_id, prompt):
    return http_json(
        f"{API}/sdapi/v1/job/submit",
        {
            "prompt": prompt,
            "negative_prompt": WAN_NEGATIVE,
            "steps": 6,
            "cfg_scale": 1.0,
            "lora_scale": 0.85,
            "lora_id": lora_id,
            "mask_target": "all_clothes",
            "skin_pre_adapt": True,
            "width": 480,
            "height": 832,
            "is_video": True,
            "video_duration_seconds": 5,
            "init_images": [b64img],
            "denoising_strength": 1.0,
        },
        timeout=30,
    )


def poll_job(call_id, media_type="video", max_wait=540):
    url = f"{API}/sdapi/v1/job/status/{call_id}?media_type={media_type}"
    start = time.time()
    while time.time() - start < max_wait:
        time.sleep(3)
        try:
            data = http_json(url, timeout=20)
        except Exception:
            continue
        status = data.get("status")
        if status == "completed":
            return data
        if status == "failed":
            raise RuntimeError(data.get("error") or "job failed")
    raise TimeoutError("job timeout")


def mp4_to_gif(mp4_path, gif_path, fps=10, width=320):
    ffmpeg = imageio_ffmpeg.get_ffmpeg_exe()
    filters = (
        f"fps={fps},scale={width}:-2:flags=lanczos,"
        "split[s0][s1];[s0]palettegen=max_colors=128[p];"
        "[s1][p]paletteuse=dither=bayer"
    )
    subprocess.run(
        [ffmpeg, "-y", "-i", mp4_path, "-vf", filters, gif_path],
        check=True,
        capture_output=True,
    )


def main():
    only = set(sys.argv[1:])
    with open(IMG_PATH, "rb") as f:
        b64img = base64.b64encode(f.read()).decode()

    presets = PRESETS
    exported = os.path.join(ROOT, "pruebas", "video_presets.json")
    if os.path.exists(exported):
        with open(exported) as f:
            presets = json.load(f)
        print(f"Usando {len(presets)} presets exportados de presets.js")

    for preset_id, lora_id, prompt in presets:
        if only and preset_id not in only:
            continue
        os.makedirs(OUT_BASE, exist_ok=True)
        gif_path = os.path.join(OUT_BASE, f"{preset_id}.gif")
        if os.path.exists(gif_path):
            print(f"[skip] {preset_id} ya tiene GIF")
            continue

        print(f"[gen ] {preset_id} (lora={lora_id}) ...", flush=True)
        try:
            submit = submit_job(b64img, lora_id, prompt)
            call_id = submit["call_id"]
            data = poll_job(call_id, submit.get("media_type", "video"))
            video_b64 = data["video"]
        except Exception as e:
            print(f"[fail] {preset_id}: {e}")
            continue

        with tempfile.NamedTemporaryFile(
            suffix=".mp4", delete=False
        ) as tmp:
            tmp.write(base64.b64decode(video_b64))
            tmp_path = tmp.name
        try:
            mp4_to_gif(tmp_path, gif_path)
            size_kb = os.path.getsize(gif_path) // 1024
            print(f"[ ok ] {gif_path} ({size_kb} KB)")
        finally:
            os.unlink(tmp_path)


if __name__ == "__main__":
    main()
