"""Validacion unica Wan 2.2 en dev: boot + 2 videos (simple + str1p), seed 37.

Secuencial a proposito: evita escalar un segundo contenedor A100.
Uso: python3 tools/test_wan22.py
"""
import base64
import json
import os
import sys
import time
import urllib.request

BASE = "https://leoonardo170--estudio-ia-serverless-dev-api.us-east.modal.run"
OUT = os.path.join(os.path.dirname(__file__), "..", "pruebas", "wan22-validacion")
os.makedirs(OUT, exist_ok=True)


def req(method, path, data=None, timeout=600):
    url = BASE + path
    body = json.dumps(data).encode() if data is not None else None
    r = urllib.request.Request(url, data=body, method=method)
    if body:
        r.add_header("Content-Type", "application/json")
    with urllib.request.urlopen(r, timeout=timeout) as resp:
        return json.loads(resp.read())


def billing():
    return req("GET", "/sdapi/v1/billing-status")["remaining_usd"]


def wait_job(call_id, label, timeout=900):
    t0 = time.time()
    while time.time() - t0 < timeout:
        st = req("GET", f"/sdapi/v1/job/status/{call_id}?media_type=video")
        if st.get("status") == "completed":
            return st["video"], time.time() - t0
        if st.get("status") == "failed":
            raise RuntimeError(f"{label} fallo: {st.get('error')}")
        prog = (st.get("progress") or {}).get("phase", "?")
        print(f"  [{label}] {int(time.time()-t0)}s fase={prog}", flush=True)
        time.sleep(12)
    raise TimeoutError(f"{label} timeout")


def submit(payload):
    resp = req("POST", "/sdapi/v1/job/submit", payload)
    print(f"  submit -> {resp.get('call_id')}", flush=True)
    return resp["call_id"]


def main():
    ref_path = os.path.join(os.path.dirname(__file__), "..", "pruebas", "reference.JPG")
    img_b64 = base64.b64encode(open(ref_path, "rb").read()).decode()

    bal0 = billing()
    print(f"saldo inicial: ${bal0}", flush=True)

    # 1) warm wan22 (el boot es la validacion de arranque)
    print("calentando wan22 (boot frio + descarga si falta)...", flush=True)
    t0 = time.time()
    while time.time() - t0 < 1500:
        w = req("GET", "/sdapi/v1/video/warm?engine=wan22")
        if w.get("ready"):
            print(f"  GPU wan22 lista en {int(time.time()-t0)}s", flush=True)
            break
        if w.get("error"):
            print(f"  boot error: {w['error']}", flush=True)
        time.sleep(15)
    else:
        raise TimeoutError("warm wan22 timeout")

    base_payload = {
        "init_images": [img_b64],
        "video_duration_seconds": 5,
        "seed": 37,
        "steps": 6,
        "cfg_scale": 1.0,
        "engine": "wan22",
        "negative_prompt": (
            "Bright tones, overexposed, static, blurred details, "
            "worst quality, low quality, deformed, distorted, watermark, "
            "camera zoom, camera pan, moving background"
        ),
    }

    results = {}
    # 2) video simple sin LoRA
    p1 = dict(base_payload)
    p1["prompt"] = (
        "The woman breathes naturally, subtle chest movement, blinks softly, "
        "hair swaying gently, static camera, no zoom"
    )
    cid = submit(p1)
    v, dt = wait_job(cid, "simple")
    open(os.path.join(OUT, "wan22_simple_seed37.mp4"), "wb").write(base64.b64decode(v))
    results["simple"] = dt
    print(f"  simple listo en {int(dt)}s", flush=True)

    # 3) preset undress str1p (valida compatibilidad LoRA 2.1 en low-noise)
    p2 = dict(base_payload)
    p2["prompt"] = (
        "str1p. The woman starts fully clothed, looks at the camera, slides her "
        "top down past her shoulders and chest instead of pulling it over her "
        "head, the fabric moving away from her face and neck, revealing her bare "
        "breasts naturally, slow sensual motion, static camera"
    )
    p2["lora_id"] = "str1p"
    p2["lora_scale"] = 0.85
    p2["body_only"] = True
    cid = submit(p2)
    v, dt = wait_job(cid, "str1p")
    open(os.path.join(OUT, "wan22_str1p_seed37.mp4"), "wb").write(base64.b64decode(v))
    results["str1p"] = dt
    print(f"  str1p listo en {int(dt)}s", flush=True)

    bal1 = billing()
    reporte = {
        "saldo_inicial": bal0,
        "saldo_final": bal1,
        "costo_total": round(bal0 - bal1, 2),
        "tiempos": results,
    }
    with open(os.path.join(OUT, "billing.json"), "w") as f:
        json.dump(reporte, f, indent=2)
    print(f"\nCOSTO TOTAL: ${reporte['costo_total']} (saldo final ${bal1})", flush=True)


if __name__ == "__main__":
    sys.exit(main())
