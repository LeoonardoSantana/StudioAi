"""
Servidor Serverless de Estudio IA en Modal.com (solo video)
----------------------------------------------
- Wan 2.1 I2V Lightning a 81 fotogramas por segmento.
- Videos de 5s/10s/20s generados como 1/2/4 segmentos consecutivos, usando el
  último fotograma real como imagen inicial del siguiente segmento.
- Cola asíncrona con call_id + idempotencia por client_job_id.
"""

import base64
import io
import os
import random
import tempfile
import time
import modal

# =====================================================================
# 1. REPOSITORIOS PÚBLICOS VERIFICADOS (HUGGINGFACE / CIVITAI)
# =====================================================================

WAN_LIGHTNING_BF16_REPO = "magespace/Wan2.1-I2V-14B-480P-Lightning-Diffusers"

# LoRAs nativos Wan 2.2: pares high/low noise. Los high van al transformer
# (experto high-noise), los low al transformer_2 (low-noise).
# "nsfw22_missionary" mezcla autores (redflagcitymayor no publico low):
# best-effort documentado, mismo concepto en ambos archivos.
WAN22_NATIVE_LORAS = {
    "nsfw22_general": {
        "high": (
            "https://huggingface.co/lopi999/Wan2.2-I2V_General-NSFW-LoRA"
            "/resolve/main/NSFW-22-H-e8.safetensors"
        ),
        "low": (
            "https://huggingface.co/lopi999/Wan2.2-I2V_General-NSFW-LoRA"
            "/resolve/main/NSFW-22-L-e8.safetensors"
        ),
    },
    "nsfw22_cumshot": {
        "high": (
            "https://huggingface.co/Garnish8756/wan2.2-i2v-cumshot-v1.0"
            "/resolve/main/wan2.2-i2v-high-cumshot-v1.0.safetensors"
        ),
        "low": (
            "https://huggingface.co/Garnish8756/wan2.2-i2v-cumshot-v1.0"
            "/resolve/main/wan2.2-i2v-low-cumshot-v1.0.safetensors"
        ),
    },
    "nsfw22_missionary": {
        "high": (
            "https://huggingface.co/redflagcitymayor/"
            "wan2.2-i2v-missionary-high-14b-lora/resolve/main/"
            "Wan2.2%20-%20I2V%20-%20Missionary%20Sex%20-%20HIGH%2014B"
            ".safetensors"
        ),
        "low": (
            "https://huggingface.co/wangkanai/wan22-fp8-i2v-loras-nsfw"
            "/resolve/main/loras/wan/"
            "wan22-action-missionary-pov-i2v-low.safetensors"
        ),
    },
    "nsfw22_pov": {
        "high": (
            "https://huggingface.co/SlartyG/wan2.2-i2v-pov-v1.0"
            "/resolve/main/wan2.2-i2v-high-pov-insertion-v1.0.safetensors"
        ),
        "low": (
            "https://huggingface.co/SlartyG/wan2.2-i2v-pov-v1.0"
            "/resolve/main/wan2.2-i2v-low-pov-insertion-v1.0.safetensors"
        ),
    },
    "nsfw22_pulldown": {
        "high": (
            "https://huggingface.co/deepBD/Gen2.2/resolve/main/"
            "rip%20full%20dress/PullDownAllClothes_V1_H_Wan2-2_i2v_A14B"
            ".safetensors"
        ),
        "low": (
            "https://huggingface.co/deepBD/Gen2.2/resolve/main/"
            "rip%20full%20dress/PullDownAllClothes_V1_L_Wan2-2_i2v_A14B"
            ".safetensors"
        ),
    },
    "nsfw22_breasts": {
        "high": (
            "https://huggingface.co/JERRYNPC/WAN2.2-LORA-NSFW/resolve/main/"
            "Wan2.2%20-%20T2V%20-%20Big%20Perky%20Breasts%20-%20HIGH%2014B"
            ".safetensors"
        ),
        "low": (
            "https://huggingface.co/JERRYNPC/WAN2.2-LORA-NSFW/resolve/main/"
            "Wan2.2%20-%20T2V%20-%20Big%20Perky%20Breasts%20-%20LOW%2014B"
            ".safetensors"
        ),
    },
}

CIVITAI_WAN_LORAS = {
    # --- Originales (Chroma111 / wangkanai mirrors) ---
    "str1p": (
        "https://huggingface.co/Chroma111/CivitAI-Archive/resolve/main/"
        "wan_video/str1p_v1.safetensors"
    ),
    "tittydrop": (
        "https://huggingface.co/Chroma111/CivitAI-Archive/resolve/main/"
        "wan_video/I2V-tittydrop-e26.safetensors"
    ),
    "clothes_on_off": (
        "https://huggingface.co/Chroma111/CivitAI-Archive/resolve/main/"
        "wan_video/Wan_ClothesOnOff_Trend.safetensors"
    ),
    "bounce": (
        "https://huggingface.co/wangkanai/wan21-fp8-loras-nsfw/resolve/main/"
        "loras/wan/wan21-action-bounce-v1.safetensors"
    ),
    "boob_grab": (
        "https://huggingface.co/Chroma111/CivitAI-Archive/resolve/main/"
        "wan_video/boob_grab_epoch045.safetensors"
    ),
    # --- Chroma111/CivitAI-Archive (nuevos) ---
    "outfit_change": (
        "https://huggingface.co/Chroma111/CivitAI-Archive/resolve/main/"
        "wan_video/SuddenOutfitChange_V03.safetensors"
    ),
    "rip_shura": (
        "https://huggingface.co/Chroma111/CivitAI-Archive/resolve/main/"
        "wan_video/rip-shura-000006.safetensors"
    ),
    "pulldown_shura": (
        "https://huggingface.co/Chroma111/CivitAI-Archive/resolve/main/"
        "wan_video/pulldown-shura-final-000006.safetensors"
    ),
    "before_after": (
        "https://huggingface.co/Chroma111/CivitAI-Archive/resolve/main/"
        "wan_video/wan_i2v-480p-beforeafter_v1.safetensors"
    ),
    "woman_undressing": (
        "https://huggingface.co/Chroma111/CivitAI-Archive/resolve/main/"
        "wan_video/woman_undressing_v1.0_wan14b_epoch048.safetensors"
    ),
    "tittydrop_t2v": (
        "https://huggingface.co/Chroma111/CivitAI-Archive/resolve/main/"
        "wan_video/wan_tittydrop_v1_t2v_14b.safetensors"
    ),
    # --- wangkanai/wan21-fp8-loras-nsfw ---
    "missionary_pov": (
        "https://huggingface.co/wangkanai/wan21-fp8-loras-nsfw/resolve/main/"
        "loras/wan/wan21-action-missionary-pov-i2v-v2.safetensors"
    ),
    "doggypov": (
        "https://huggingface.co/wangkanai/wan21-fp8-loras-nsfw/resolve/main/"
        "loras/wan/wan21-action-doggypov-v2.safetensors"
    ),
    "front_doggy": (
        "https://huggingface.co/wangkanai/wan21-fp8-loras-nsfw/resolve/main/"
        "loras/wan/wan21-action-front-doggy-plow-v2.safetensors"
    ),
    "orgasm_i2v": (
        "https://huggingface.co/wangkanai/wan21-fp8-loras-nsfw/resolve/main/"
        "loras/wan/wan21-action-orgasm-i2v-720p.safetensors"
    ),
    "doggystyle_front_t2v": (
        "https://huggingface.co/wangkanai/wan21-fp8-loras-nsfw/resolve/main/"
        "loras/wan/wan21-action-doggystylefromfront-t2v.safetensors"
    ),
    "missionary_pov_t2v": (
        "https://huggingface.co/wangkanai/wan21-fp8-loras-nsfw/resolve/main/"
        "loras/wan/wan21-action-missionary-pov-v2.safetensors"
    ),
    "orgasm_t2v": (
        "https://huggingface.co/wangkanai/wan21-fp8-loras-nsfw/resolve/main/"
        "loras/wan/wan21-action-orgasm-v2-t2v-14b.safetensors"
    ),
    # --- kimjob/wan_i2v_NSFW_lora (colección Wan 2.1 I2V) ---
    "cowgirl": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/c0wg1rl_WAN-i2v-480p-80.safetensors"
    ),
    "pov_missionary_i2v": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/wan_pov_missionary_i2v_v1.1.safetensors"
    ),
    "squirt_i2v": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/wan-i2v-squirt-k3nk-234epo.safetensors"
    ),
    "jelly_hips": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/wan-jelly-hips-i2v-16epo-k3nk.safetensors"
    ),
    "fingering": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/fingering_i2v_e248.safetensors"
    ),
    "holdup": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/i2v_480p_zxtp_holdup_v1.safetensors"
    ),
    "anal_insertion": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/wan2.1-i2v-480p-anal-insertion-v1.0.safetensors"
    ),
    "pov_insertion": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/wan2.1-i2v-480p-pov-insertion-v1.0.safetensors"
    ),
    "flaccid": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/wan2.1-i2v-480p-flaccid-v1.0.safetensors"
    ),
    "cumshot": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/wan_cumshot_i2v.safetensors"
    ),
    "female_masturbation": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/wan_female_masturbation.safetensors"
    ),
    "kissing": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/WAN_Passionate_Kissing_v1.safetensors"
    ),
    "spanking": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/spanking_for_wan_v1_e128.safetensors"
    ),
    "standing_doggy": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/standingdoggy-shura-000005.safetensors"
    ),
    "sex_machine": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/sexmachine-shura-000003.safetensors"
    ),
    "squirt_shura": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/squirt-shura-final-000003.safetensors"
    ),
    "lactate_shura": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/lactate-shura-000002.safetensors"
    ),
    "fmas_shura": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/fmas-shura-final-000003.safetensors"
    ),
    "titfuck": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/BetterTitfuck_v4_July2025.safetensors"
    ),
    "hand_panties": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/I2V%20-%20Hand%20in%20Panties%20v4%20-%20720p.safetensors"
    ),
    "pov_handjob": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/I2V%20-%20POV%20Handjob.safetensors"
    ),
    "deepthroat": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/jfj-deepthroat-v1.safetensors"
    ),
    "ult_deepthroat": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/wan-ultimatedeepthroat-182epo-k3nk.safetensors"
    ),
    "fullnelson": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/wan-fullnelson-v3-60epo-k3nk.safetensors"
    ),
    "ahegao": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/ahegao_v1_e35_wan.safetensors"
    ),
    "nipple_suck": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/nippleSuckWan_e40.safetensors"
    ),
    "cunnilingus": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/cunn_wan_epoch_80.safetensors"
    ),
    "dildo_ride": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/dildo_ride-14b-v2.safetensors"
    ),
    "masturbation_cumshot": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/masturbation_cumshot_v1.1_e310.safetensors"
    ),
    "two_fingers": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/WanTwoFingers.safetensors"
    ),
    "erect_penis": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/erect_penis_epoch_80.safetensors"
    ),
    "genitals_helper": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/genitals_helper_v1.0_e219.safetensors"
    ),
    "walking_back": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/P002-The-Walking-Back-i2v-v20-000010_converted.safetensors"
    ),
    "dogeza": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/Dogeza.safetensors"
    ),
    "forward_bends": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/BouncingForwardBendsV01.safetensors"
    ),
    "slap": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/slap-v3.safetensors"
    ),
    "hand_panties_v3": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/T2V-I2V_h4nd_p4nties_v3.safetensors"
    ),
    "kiss_you": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/kiss%20you_V2_wan_comfy.safetensors"
    ),
    "dr34mj0b": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/WAN_dr34mj0b.safetensors"
    ),
    "innie_pussy_t2v": (
        "https://huggingface.co/kimjob/wan_i2v_NSFW_lora/resolve/main/"
        "loras/T2V%20-%20Innie%20Pussy%20v2%20-%2014B.safetensors"
    ),
}

VOLUME_PATH = "/models"
vol = modal.Volume.from_name("estudio-ia-models-vol", create_if_missing=True)

# Dict compartido worker <-> router web: progreso real por llamada y estado
# del arranque del motor de video (no hay otra forma de ver dentro del boot).
JOB_PROGRESS_DICT_NAME = "estudio-ia-job-progress"


def _job_progress_dict():
    return modal.Dict.from_name(
        JOB_PROGRESS_DICT_NAME, create_if_missing=True
    )

MODAL_CREDIT_BUDGET_USD = float(
    os.environ.get("MODAL_CREDIT_BUDGET_USD", "30.00")
)
MIN_GENERATION_CREDIT_USD = float(
    os.environ.get("MODAL_MIN_GENERATION_CREDIT_USD", "1.00")
)


def download_video_deps():
    """Cachea el modelo de pose YOLOv8 (YOLOv8)."""
    from ultralytics import YOLO

    YOLO("/root/models/yolov8n-pose.pt")


engine_image = (
    modal.Image.debian_slim(python_version="3.11")
    .apt_install("wget", "ffmpeg", "libgl1", "libglib2.0-0")
    .pip_install(
        "torch==2.6.0",
        "torchvision==0.21.0",
        "diffusers>=0.38.0,<0.39.0",
        "transformers>=4.51.0,<5",
        "accelerate>=1.4.0",
        "peft>=0.15.0",
        "torchao>=0.8.0,<0.10.0",
        "safetensors>=0.5.2",
        "fastapi[standard]==0.115.8",
        "pillow==11.1.0",
        "imageio==2.37.0",
        "imageio-ffmpeg==0.6.0",
        "ftfy==6.3.1",
        "omegaconf==2.3.0",
        "huggingface_hub[hf_xet]>=0.29.0,<1",
        "opencv-python-headless==4.11.0.86",
        "ultralytics==8.3.75",
    )
    .env({"HF_XET_HIGH_PERFORMANCE": "1"})
    .run_function(download_video_deps)
    .add_local_dir(
        os.path.join(os.path.dirname(os.path.abspath(__file__)), "rife"),
        "/root/rife",
    )
)

app = modal.App(
    os.environ.get("STUDIO_APP_NAME") or "estudio-ia-serverless",
    image=engine_image,
)


# =====================================================================
# LOGICA DE GENERACION COMPARTIDA (CORE)
# =====================================================================
class VideoCore:
    def _setup_pose(self):
        try:
            from ultralytics import YOLO

            self.pose_model = YOLO("/root/models/yolov8n-pose.pt")
        except Exception as e:
            print(f"Video pose model warn: {e}")
            self.pose_model = None

    def _scan_loras(self):
        self.lora_paths = {}
        for lora_id in CIVITAI_WAN_LORAS:
            lpath = f"{self.lora_dir}/{lora_id}.safetensors"
            if os.path.exists(lpath) and os.path.getsize(lpath) > 10000:
                self.lora_paths[lora_id] = lpath
        for lora_id in WAN22_NATIVE_LORAS:
            for part in ("high", "low"):
                lpath = f"{self.lora_dir}/{lora_id}_{part}.safetensors"
                if os.path.exists(lpath) and os.path.getsize(lpath) > 10000:
                    self.lora_paths[f"{lora_id}_{part}"] = lpath
        vol.commit()

    def _ensure_native_pair(self, lora_id):
        """Descarga bajo demanda el par high/low de un nativo 2.2."""
        spec = WAN22_NATIVE_LORAS.get(lora_id)
        if not spec:
            return None
        paths = {}
        for part in ("high", "low"):
            key = f"{lora_id}_{part}"
            lpath = self.lora_paths.get(key) or os.path.join(
                self.lora_dir, f"{key}.safetensors"
            )
            if not (os.path.exists(lpath) and os.path.getsize(lpath) > 10000):
                import urllib.request

                try:
                    print(f"Descargando LoRA nativo {key}...")
                    urllib.request.urlretrieve(spec[part], lpath)
                    vol.commit()
                except Exception as e:
                    print(f"native LoRA download failed {key}: {e}")
                    try:
                        if os.path.exists(lpath):
                            os.remove(lpath)
                    except OSError:
                        pass
                    return None
                if not (
                    os.path.exists(lpath) and os.path.getsize(lpath) > 10000
                ):
                    return None
            self.lora_paths[key] = lpath
            paths[part] = lpath
        return paths

    def _setup_rife(self):
        # RIFE v4.6 (interpolacion 2x): codigo vendored en /root/rife,
        # pesos versionados del zip del mirror Bash2X (mismo release v4.6).
        rife_weights_dir = f"{VOLUME_PATH}/rife_weights"
        os.makedirs(rife_weights_dir, exist_ok=True)
        if not os.path.exists(f"{rife_weights_dir}/flownet.pkl"):
            import io
            import urllib.request
            import zipfile
            zip_url = (
                "https://huggingface.co/Bash2X/RIFE-Models"
                "/resolve/main/RIFE_v4.6.zip"
            )
            with urllib.request.urlopen(zip_url) as resp:
                zdata = io.BytesIO(resp.read())
            with zipfile.ZipFile(zdata) as zf:
                with zf.open("flownet.pkl") as zin:
                    with open(f"{rife_weights_dir}/flownet.pkl", "wb") as fout:
                        fout.write(zin.read())
            vol.commit()
        from rife.RIFE_HDv3 import Model as RifeModel
        self.rife = RifeModel()
        self.rife.load_model(rife_weights_dir, -1)
        self.rife.eval()
        self.rife.device()
        print("RIFE cargado para interpolacion 2x")

    def warmup(self):
        """Ping barato: solo corre cuando el contenedor ya terminó setup()."""
        return {"ok": True}

    def _report_job_progress(self, data: dict):
        call_id = getattr(self, "_job_call_id", None)
        if not call_id:
            return
        try:
            _job_progress_dict().put(
                f"job:{call_id}", {**data, "t": time.time()}
            )
        except Exception:
            pass

    def _ensure_lora_path(self, lora_id: str):
        url = CIVITAI_WAN_LORAS.get(lora_id)
        if not url:
            return None
        lpath = self.lora_paths.get(lora_id) or os.path.join(
            self.lora_dir, f"{lora_id}.safetensors"
        )
        if not (os.path.exists(lpath) and os.path.getsize(lpath) > 10000):
            import urllib.request

            try:
                print(f"Descargando LoRA {lora_id} bajo demanda...")
                urllib.request.urlretrieve(url, lpath)
                vol.commit()
            except Exception as e:
                print(f"LoRA download failed {lora_id}: {e}")
                try:
                    if os.path.exists(lpath):
                        os.remove(lpath)
                except OSError:
                    pass
                return None
            if not (
                os.path.exists(lpath) and os.path.getsize(lpath) > 10000
            ):
                return None
        self.lora_paths[lora_id] = lpath
        return lpath

    def _select_lora_for_request(self, payload: dict):
        lora_id = payload.get("lora_id")
        if lora_id == "none":
            return None
        if lora_id in CIVITAI_WAN_LORAS or lora_id in WAN22_NATIVE_LORAS:
            return lora_id
        prompt_low = str(payload.get("prompt", "")).lower()
        if "str1p" in prompt_low or "takes off" in prompt_low:
            return "str1p"
        if "revealing her breasts" in prompt_low or "pulling up" in prompt_low:
            return "tittydrop"
        if "covers the view" in prompt_low:
            return "clothes_on_off"
        if "fondling" in prompt_low or "groping" in prompt_low:
            return "boob_grab"
        return "bounce"

    @staticmethod
    def _to_uint8_rgb(frame):
        import numpy as np
        from PIL import Image

        if isinstance(frame, Image.Image):
            arr = np.array(frame, dtype=np.float32)
        else:
            arr = np.array(frame, dtype=np.float32)
        arr = np.nan_to_num(arr, nan=0.0, posinf=255.0, neginf=0.0)
        if arr.size == 0:
            raise ValueError("Frame vacío devuelto por Wan")
        if float(arr.max()) <= 1.05:
            arr = arr * 255.0
        return np.clip(arr, 0.0, 255.0).astype(np.uint8)

    @staticmethod
    def _decode_payload_image(raw_img):
        from PIL import Image

        if "," in raw_img:
            raw_img = raw_img.split(",", 1)[1]
        return Image.open(
            io.BytesIO(base64.b64decode(raw_img))
        ).convert("RGB")

    def _detect_face_state(self, pil_img):
        import cv2
        import numpy as np

        w, h = pil_img.size
        face_pts = []
        shoulder_pts = []
        face_box = None
        has_person = False

        if self.pose_model is not None:
            try:
                pose_res = self.pose_model.predict(
                    np.array(pil_img), verbose=False
                )
                if (
                    pose_res
                    and pose_res[0].keypoints is not None
                    and len(pose_res[0].keypoints.xy) > 0
                ):
                    people_kpts = pose_res[0].keypoints.xy.cpu().numpy()
                    raw_conf = getattr(
                        pose_res[0].keypoints, "conf", None
                    )
                    people_conf = (
                        raw_conf.cpu().numpy()
                        if raw_conf is not None
                        else None
                    )
                    person_idx = 0
                    raw_boxes = getattr(pose_res[0], "boxes", None)
                    if raw_boxes is not None and raw_boxes.xyxy is not None:
                        boxes = raw_boxes.xyxy.cpu().numpy()
                        if len(boxes) > 0:
                            areas = (
                                (boxes[:, 2] - boxes[:, 0])
                                * (boxes[:, 3] - boxes[:, 1])
                            )
                            person_idx = int(np.argmax(areas))
                            has_person = True
                    if len(people_kpts) > 0:
                        has_person = True
                    if person_idx < len(people_kpts):
                        kpts = people_kpts[person_idx]
                        conf = (
                            people_conf[person_idx]
                            if people_conf is not None
                            and person_idx < len(people_conf)
                            else None
                        )

                        def kp_ok(idx):
                            if kpts[idx][0] <= 1 or kpts[idx][1] <= 1:
                                return False
                            return (
                                conf is None
                                or float(conf[idx]) >= 0.25
                            )

                        face_pts = [
                            kpts[i] for i in range(5) if kp_ok(i)
                        ]
                        shoulder_pts = [
                            kpts[i] for i in (5, 6) if kp_ok(i)
                        ]
            except Exception as e:
                print(f"Video face pose warn: {e}")

        if face_pts:
            xs = [float(p[0]) for p in face_pts]
            ys = [float(p[1]) for p in face_pts]
            min_x, max_x = min(xs), max(xs)
            min_y, max_y = min(ys), max(ys)
            face_h = max(28.0, max_y - min_y)
            x1 = min_x - face_h * 0.80
            x2 = max_x + face_h * 0.80
            y1 = min_y - face_h * 1.45
            y2 = max_y + face_h * 0.85
            if len(shoulder_pts) == 2:
                sh_dist = max(
                    48.0,
                    abs(
                        float(shoulder_pts[0][0])
                        - float(shoulder_pts[1][0])
                    ),
                )
                shoulder_y = (
                    float(shoulder_pts[0][1])
                    + float(shoulder_pts[1][1])
                ) * 0.5
                face_w = max(face_h * 1.65, sh_dist * 0.58)
                cx = (min_x + max_x) * 0.5
                x1 = min(x1, cx - face_w * 0.5)
                x2 = max(x2, cx + face_w * 0.5)
                y1 = min(y1, shoulder_y - sh_dist * 0.92)
                y2 = max(y2, shoulder_y + sh_dist * 0.08)
            face_box = (
                int(max(0, x1)),
                int(max(0, y1)),
                int(min(w, x2)),
                int(min(h, y2)),
            )
        elif len(shoulder_pts) == 2:
            sh_dist = max(
                48.0,
                abs(
                    float(shoulder_pts[0][0])
                    - float(shoulder_pts[1][0])
                ),
            )
            cx = (
                float(shoulder_pts[0][0]) + float(shoulder_pts[1][0])
            ) * 0.5
            shoulder_y = (
                float(shoulder_pts[0][1]) + float(shoulder_pts[1][1])
            ) * 0.5
            face_w = sh_dist * 0.58
            face_h = sh_dist * 0.74
            face_box = (
                int(max(0, cx - face_w * 0.5)),
                int(max(0, shoulder_y - face_h)),
                int(min(w, cx + face_w * 0.5)),
                int(min(h, shoulder_y + sh_dist * 0.08)),
            )

        if not face_pts:
            try:
                gray = cv2.cvtColor(
                    np.array(pil_img), cv2.COLOR_RGB2GRAY
                )
                cascade = cv2.CascadeClassifier(
                    cv2.data.haarcascades
                    + "haarcascade_frontalface_default.xml"
                )
                faces = cascade.detectMultiScale(
                    gray,
                    scaleFactor=1.08,
                    minNeighbors=5,
                    minSize=(28, 28),
                )
                if len(faces) > 0:
                    x, y, fw, fh = max(
                        faces, key=lambda b: int(b[2] * b[3])
                    )
                    face_box = (
                        int(x - fw * 0.10),
                        int(y - fh * 0.10),
                        int(x + fw * 1.10),
                        int(y + fh * 1.10),
                    )
                    face_box = (
                        max(0, face_box[0]),
                        max(0, face_box[1]),
                        min(w, face_box[2]),
                        min(h, face_box[3]),
                    )
                    roi = gray[
                        face_box[1] : face_box[3],
                        face_box[0] : face_box[2],
                    ]
                    eye_cascade = cv2.CascadeClassifier(
                        cv2.data.haarcascades + "haarcascade_eye.xml"
                    )
                    eyes = eye_cascade.detectMultiScale(
                        roi,
                        scaleFactor=1.10,
                        minNeighbors=4,
                        minSize=(8, 8),
                    )
                    touches_border = (
                        face_box[0] <= 6
                        or face_box[1] <= 6
                        or face_box[2] >= w - 6
                        or face_box[3] >= h - 6
                    )
                    status = (
                        "complete"
                        if len(eyes) >= 2 and not touches_border
                        else "partial"
                    )
                    return {
                        "status": status,
                        "face_box": face_box,
                        "face_points": 0,
                        "has_person": has_person,
                    }
            except Exception as e:
                print(f"Video haar face warn: {e}")

        touches_border = False
        if face_box:
            touches_border = (
                face_box[0] <= 6
                or face_box[1] <= 6
                or face_box[2] >= w - 6
                or face_box[3] >= h - 6
            )
        complete = (
            len(face_pts) >= 4
            and not touches_border
            and face_box is not None
        )
        status = "complete" if complete else (
            "partial" if face_pts else "absent"
        )
        return {
            "status": status,
            "face_box": face_box,
            "face_points": len(face_pts),
            "has_person": has_person,
        }

    @staticmethod
    def _sanitize_body_only_prompt(prompt: str) -> str:
        import re

        replacements = [
            (
                r"alluring smile looking at (the )?viewer",
                "keeping the same visible face region and head position",
            ),
            (
                r"with a natural smile and gentle movement",
                "with gentle movement while keeping the same face visibility and head position",
            ),
            (
                r"smiles? at (the )?(camera|viewer)",
                "keeps the same visible face region and head position",
            ),
            (
                r"looks? at (the )?(camera|viewer)",
                "keeps the same visible face region and head position",
            ),
            (
                r"looking at (the )?(camera|viewer)",
                "keeping the same visible face region and head position",
            ),
            (
                r"seductive expression",
                "natural body motion",
            ),
            (
                r"natural smile",
                "gentle body motion",
            ),
            (
                r"smiles?",
                "keeps the same visible face region and head position",
            ),
            (
                r"eye contact( with the camera)?",
                "same visible face region and head position",
            ),
            (
                r"faces? the camera",
                "keeps the same visible face region and head position",
            ),
        ]
        out = str(prompt or "")
        for pattern, replacement in replacements:
            out = re.sub(
                pattern,
                replacement,
                out,
                flags=re.IGNORECASE,
            )
        return out

    @staticmethod
    def _continuation_prompt(
        lora_id: str, chunk_index: int, total_chunks: int
    ) -> str:
        sequences = {
            "str1p": [
                (
                    "the woman is now topless, keeps eye contact with the "
                    "camera, slowly turns her shoulders, shifts her weight "
                    "and lets her bare breasts move naturally, same body, "
                    "same background, static camera, no camera movement"
                ),
                (
                    "the topless woman continues posing, raises one hand "
                    "through her hair, changes posture slightly and gently "
                    "shakes her breasts, same body, same background, "
                    "static camera, no camera movement"
                ),
                (
                    "for the final segment the topless woman leans slightly "
                    "forward, smiles, brings her shoulders together and "
                    "settles into a confident nude pose, same body, same "
                    "background, static camera, no camera movement"
                ),
            ],
            "tittydrop": [
                (
                    "the woman keeps her top lifted, bare breasts fully "
                    "visible, gently bounces them and changes her posture, "
                    "same body, same background, static camera"
                ),
                (
                    "the topless woman adjusts her lifted top with one hand, "
                    "turns slightly and lets her breasts move naturally, "
                    "same body, same background, static camera"
                ),
                (
                    "for the final segment the topless woman lowers her "
                    "hands, smiles at the camera and settles into a natural "
                    "pose, same body, same background, static camera"
                ),
            ],
            "clothes_on_off": [
                (
                    "the woman is now completely nude, slowly turns her "
                    "shoulders and hips, moves naturally and keeps eye "
                    "contact, same body, same background, static camera"
                ),
                (
                    "the nude woman takes a small step in place, changes "
                    "posture, runs one hand through her hair and keeps "
                    "moving naturally, same body, same background, "
                    "static camera"
                ),
                (
                    "for the final segment the nude woman faces the camera, "
                    "smiles, lifts her chest slightly and settles into a "
                    "confident pose, same body, same background, "
                    "static camera"
                ),
            ],
            "bounce": [
                (
                    "the nude woman changes rhythm, rolls her hips slowly "
                    "and lets her breasts sway with realistic physics, "
                    "same body, same background, static camera"
                ),
                (
                    "the nude woman leans forward slightly, shakes her "
                    "breasts gently, then returns upright while smiling, "
                    "same body, same background, static camera"
                ),
                (
                    "for the final segment the nude woman slows down, "
                    "settles into a sensual pose and keeps subtle natural "
                    "breast motion, same body, same background, "
                    "static camera"
                ),
            ],
            "boob_grab": [
                (
                    "the woman lifts her bare breasts with both hands, "
                    "changes pressure gently and looks at the camera, "
                    "same body, same background, static camera"
                ),
                (
                    "the woman slides her fingertips around her breasts, "
                    "presses them softly together and smiles seductively, "
                    "same body, same background, static camera"
                ),
                (
                    "for the final segment the woman releases one hand, "
                    "keeps the other cupping her breast and settles into a "
                    "confident nude pose, same body, same background, "
                    "static camera"
                ),
            ],
        }
        seq = sequences.get(
            lora_id,
            [
                (
                    "continue the same natural motion with a slightly new "
                    "pose, preserve the same body, clothing state, face and "
                    "background, static camera"
                ),
                (
                    "finish the motion naturally, preserve the same body, "
                    "clothing state, face and background, static camera"
                ),
            ],
        )
        idx = min(max(chunk_index - 1, 0), len(seq) - 1)
        return seq[idx]

    @staticmethod
    def _body_only_continuation_prompt(
        lora_id: str, chunk_index: int
    ) -> str:
        sequences = {
            "str1p": [
                (
                    "the woman keeps her head visibility unchanged from the initial frame, "
                    "turns her shoulders slowly, shifts her weight and "
                    "lets her bare breasts move naturally, same initial framing"
                ),
                (
                    "the topless woman changes posture, moves one arm "
                    "across her torso and gently shakes her breasts while "
                    "the face remains at the same visibility and head position"
                ),
                (
                    "for the final segment the woman leans her torso "
                    "slightly forward, brings her shoulders together and "
                    "settles into a natural nude body pose, same initial framing"
                ),
            ],
            "tittydrop": [
                (
                    "the woman keeps her top lifted and her face at the "
                    "same visibility and head position, gently bounces her breasts and changes "
                    "her body posture, same initial framing"
                ),
                (
                    "the topless woman adjusts her lifted top with one "
                    "hand, turns her torso slightly and lets her breasts "
                    "move naturally, face remains at the same visibility and head position"
                ),
                (
                    "for the final segment the woman lowers her hands, "
                    "keeps her head visibility unchanged and settles into a natural "
                    "topless body pose, same initial framing"
                ),
            ],
            "clothes_on_off": [
                (
                    "the nude woman keeps her face visibility and head position unchanged, "
                    "slowly turns her shoulders and hips and moves her "
                    "body naturally, same initial framing"
                ),
                (
                    "the nude woman takes a small step in place, changes "
                    "posture and moves one arm naturally while the face "
                    "remains at the same visibility and head position"
                ),
                (
                    "for the final segment the nude woman keeps her head "
                    "visibility unchanged, lifts her chest slightly and settles "
                    "into a natural body pose, same initial framing"
                ),
            ],
            "bounce": [
                (
                    "the nude woman keeps her face visibility and head position unchanged, "
                    "rolls her hips slowly and lets her breasts sway with "
                    "realistic physics, same initial framing"
                ),
                (
                    "the nude woman leans her torso forward, shakes her "
                    "breasts gently and returns upright while the face "
                    "remains at the same visibility and head position"
                ),
                (
                    "for the final segment the nude woman slows down, "
                    "settles into a natural pose and keeps subtle breast "
                    "motion, same initial framing"
                ),
            ],
            "boob_grab": [
                (
                    "the woman lifts her bare breasts with both hands and "
                    "keeps her face visibility and head position unchanged, same body and "
                    "background, same initial framing"
                ),
                (
                    "the woman slides her fingertips around her breasts, "
                    "presses them softly together and keeps her head "
                    "visibility unchanged from the initial frame"
                ),
                (
                    "for the final segment the woman releases one hand, "
                    "keeps the other cupping her breast and settles into "
                    "a natural body pose, same initial framing"
                ),
            ],
        }
        seq = sequences.get(
            lora_id,
            [
                (
                    "the subject keeps the face visibility and head position unchanged and "
                    "continues the same natural body motion, shoulders, "
                    "torso, arms and hips move naturally, same initial framing"
                ),
                (
                    "the subject changes posture, shifts weight and keeps "
                    "the face visibility and head position unchanged while the body motion "
                    "continues naturally"
                ),
                (
                    "for the final segment the subject settles into a "
                    "natural body pose with the face remaining at the "
                    "same visibility and head position, same initial framing"
                ),
            ],
        )
        return seq[min(max(chunk_index - 1, 0), len(seq) - 1)]

    def _activate_lora(self, lora_id, scale):
        if self.current_loaded_lora != lora_id:
            try:
                self.pipe.unload_lora_weights()
            except Exception:
                pass
            self.current_loaded_lora = None
            lpath = (
                self._ensure_lora_path(lora_id) if lora_id else None
            )
            if lpath and os.path.exists(lpath):
                try:
                    self.pipe.load_lora_weights(
                        lpath, adapter_name=lora_id
                    )
                    self.pipe.set_adapters(
                        [lora_id], adapter_weights=[scale]
                    )
                    self.current_loaded_lora = lora_id
                except Exception as e:
                    print(f"Civitai LoRA warn: {e}")
                    self.current_loaded_lora = None
        if lora_id and self.current_loaded_lora == lora_id:
            try:
                self.pipe.set_adapters(
                    [lora_id], adapter_weights=[scale]
                )
            except Exception as e:
                print(f"LoRA scale warn: {e}")

    def _set_chain_lora_scale(self, lora_id, scale):
        try:
            self.pipe.set_adapters([lora_id], adapter_weights=[scale])
        except Exception as e:
            print(f"LoRA chunk scale warn: {e}")

    def _target_dimensions(self, orig_img, payload):
        if orig_img.width >= orig_img.height:
            return 832, 480
        return 480, 832

    def _rife_midframe(self, frame_a, frame_b):
        import torch
        import torch.nn.functional as F

        arr_a = self._to_uint8_rgb(frame_a)
        arr_b = self._to_uint8_rgb(frame_b)
        h, w = arr_a.shape[:2]
        t_a = torch.from_numpy(arr_a).float().permute(2, 0, 1)[None] / 255.0
        t_b = torch.from_numpy(arr_b).float().permute(2, 0, 1)[None] / 255.0
        t_a = t_a.to("cuda")
        t_b = t_b.to("cuda")
        pad_h = (32 - h % 32) % 32
        pad_w = (32 - w % 32) % 32
        if pad_h or pad_w:
            t_a = F.pad(t_a, (0, pad_w, 0, pad_h))
            t_b = F.pad(t_b, (0, pad_w, 0, pad_h))
        with torch.no_grad():
            mid = self.rife.inference(t_a, t_b)
        mid = mid[:, :, :h, :w].clamp(0, 1)
        arr = (mid[0].permute(1, 2, 0) * 255).byte().cpu().numpy()
        from PIL import Image
        return Image.fromarray(arr)

    def _interpolate_frames_2x(self, frames):
        if len(frames) < 2:
            return frames
        out = [frames[0]]
        for i in range(len(frames) - 1):
            out.append(self._rife_midframe(frames[i], frames[i + 1]))
            out.append(frames[i + 1])
        return out

    def generate_video(self, payload: dict) -> str:
        self._stack_general = bool(payload.get("stack_general"))
        import numpy as np
        import torch
        from diffusers.utils import export_to_video
        from PIL import Image

        self._job_call_id = None
        try:
            self._job_call_id = modal.current_function_call_id()
        except Exception:
            pass
        self._report_job_progress({"phase": "running"})

        torch.cuda.empty_cache()

        init_images = payload.get("init_images") or []
        if not init_images:
            raise ValueError(
                "Se requiere una imagen base en el Paso 1 para el video."
            )

        orig_img = self._decode_payload_image(init_images[0])

        target_w, target_h = self._target_dimensions(orig_img, payload)

        img = orig_img.resize((target_w, target_h), Image.LANCZOS)

        prompt = payload.get("prompt", "")
        negative_prompt = payload.get(
            "negative_prompt",
            (
                "Bright tones, overexposed, static, blurred details, "
                "worst quality, low quality, deformed, distorted, watermark, "
                "camera zoom, camera pan, moving background"
            ),
        )

        force_body_only = bool(
            payload.get("body_only") or payload.get("bodyOnly")
        )
        face_state = self._detect_face_state(img)
        face_status = face_state.get("status", "absent")
        face_box = face_state.get("face_box")
        face_mode = "complete"
        if force_body_only or face_status != "complete":
            face_mode = "body_only"
            prompt = self._sanitize_body_only_prompt(prompt)
            prompt = (
                prompt
                + ", keep the exact initial camera framing, the woman "
                + "keeps her exact original face unchanged, do not redraw "
                + "or alter her face or head in any way"
            )
            negative_prompt += (
                ", invented face, new facial identity, changed facial "
                "features, face morph, added eyes, added nose, added mouth"
            )
        print(
            "Video face mode:",
            f"status={face_status} mode={face_mode} box={face_box}",
        )

        chosen_lora = self._select_lora_for_request(payload)
        lora_scale = max(
            0.0, min(1.0, float(payload.get("lora_scale") or 0.85))
        )
        chain_steps = payload.get("chain") or []
        if not chain_steps:
            self._activate_lora(chosen_lora, lora_scale)

        req_seconds = int(payload.get("video_duration_seconds", 5))
        if chain_steps:
            chunk_frames = [81] * len(chain_steps)
            req_seconds = 5 * len(chain_steps)
        else:
            req_seconds = (
                20 if req_seconds >= 20
                else 10 if req_seconds >= 10
                else 5
            )
            target_frames = req_seconds * 16
            chunk_frames = []
            produced = 0
            while produced < target_frames:
                need = target_frames - produced
                nf = min(81, need + (1 if produced else 0))
                nf = 1 + 4 * max(1, int(round((nf - 1) / 4)))
                chunk_frames.append(nf)
                produced += nf if produced == 0 else nf - 1
        video_steps = max(4, min(10, int(payload.get("steps") or 4)))
        video_cfg = max(
            1.0, min(4.0, float(payload.get("cfg_scale") or 1.0))
        )
        raw_seed = payload.get("seed")
        seed = (
            int(raw_seed)
            if raw_seed is not None
            else random.randint(1, 2**31 - 1)
        )
        print("Video seed:", seed)
        generator = torch.Generator(device="cuda").manual_seed(seed)

        all_frames = []
        condition_img = img
        chunks_needed = len(chunk_frames)
        with torch.inference_mode():
            for chunk_idx in range(chunks_needed):
                if chain_steps:
                    step_cfg = chain_steps[chunk_idx]
                    step_lora = step_cfg.get("lora_id") or step_cfg.get(
                        "loraId"
                    )
                    step_lora_scale = max(
                        0.0,
                        min(
                            1.0,
                            float(
                                step_cfg.get(
                                    "lora_scale",
                                    step_cfg.get("loraScale", lora_scale),
                                )
                            ),
                        ),
                    )
                    self._activate_lora(step_lora, step_lora_scale)
                    chosen_lora = step_lora
                    chunk_prompt = step_cfg.get("prompt") or prompt
                    if face_mode == "body_only":
                        chunk_prompt = (
                            self._sanitize_body_only_prompt(chunk_prompt)
                            + ", keep the exact initial camera framing and "
                            + "head position, animate only torso, body, "
                            + "arms and legs, do not add new facial features "
                            + "or change the visible face region"
                        )
                    chunk_lora_scale = step_lora_scale
                else:
                    if chunk_idx == 0:
                        chunk_prompt = prompt
                    else:
                        if face_mode == "body_only":
                            chunk_prompt = self._body_only_continuation_prompt(
                                chosen_lora, chunk_idx
                            )
                        else:
                            chunk_prompt = self._continuation_prompt(
                                chosen_lora, chunk_idx, chunks_needed
                            )
                    chunk_lora_scale = 0.0
                    if self.current_loaded_lora == chosen_lora:
                        transition_loras = {
                            "str1p", "tittydrop", "clothes_on_off"
                        }
                        if face_mode == "body_only":
                            chunk_lora_scale = min(lora_scale, 0.25)
                        else:
                            chunk_lora_scale = (
                                lora_scale
                                if chunk_idx == 0
                                else (
                                    0.35
                                    if chosen_lora in transition_loras
                                    else min(lora_scale, 0.65)
                                )
                            )
                        self._set_chain_lora_scale(
                            chosen_lora, chunk_lora_scale
                        )
                def _step_cb(
                    pipe, step_index, timestep, callback_kwargs,
                    _ci=chunk_idx,
                ):
                    self._report_job_progress(
                        {
                            "phase": "diffusion",
                            "chunk": _ci,
                            "chunks": chunks_needed,
                            "step": step_index + 1,
                            "steps": video_steps,
                        }
                    )
                    return callback_kwargs

                raw_frames = list(
                    self.pipe(
                        image=condition_img,
                        prompt=chunk_prompt,
                        negative_prompt=negative_prompt,
                        height=target_h,
                        width=target_w,
                        num_frames=chunk_frames[chunk_idx],
                        guidance_scale=video_cfg,
                        num_inference_steps=video_steps,
                        generator=generator,
                        callback_on_step_end=_step_cb,
                    ).frames[0]
                )
                chunk_pil = [
                    Image.fromarray(self._to_uint8_rgb(frame))
                    for frame in raw_frames
                ]
                if chunk_idx == 0:
                    all_frames.extend(chunk_pil)
                else:
                    all_frames.extend(chunk_pil[1:])
                condition_img = chunk_pil[-1]
                print(
                    "Wan chunk",
                    chunk_idx + 1,
                    "frames=",
                    len(chunk_pil),
                    "mean=",
                    float(np.mean(self._to_uint8_rgb(raw_frames[0]))),
                    "lora=",
                    chosen_lora,
                    "lora_scale=",
                    chunk_lora_scale,
                    "chain_step=",
                    chunk_idx,
                    "chain" if chain_steps else "single",
                )
                torch.cuda.empty_cache()

        if not all_frames:
            raise ValueError("Wan 2.1 no devolvió fotogramas válidos")

        first_mean = float(np.mean(self._to_uint8_rgb(all_frames[0])))
        last_mean = float(np.mean(self._to_uint8_rgb(all_frames[-1])))
        if first_mean < 4.0 or last_mean < 4.0:
            raise ValueError(
                f"Wan generó fotogramas casi negros ({first_mean:.2f}, "
                f"{last_mean:.2f})"
            )

        target_total = req_seconds * 16
        out_frames = all_frames[:target_total]

        self._report_job_progress({"phase": "encoding"})

        with tempfile.NamedTemporaryFile(suffix=".mp4", delete=False) as tmp:
            tmp_path = tmp.name

        fps = 16
        if payload.get("interpolate", True) is not False:
            self._report_job_progress({"phase": "interpolating"})
            out_frames = self._interpolate_frames_2x(out_frames)
            fps = 32
        export_to_video(out_frames, tmp_path, fps=fps)
        with open(tmp_path, "rb") as f:
            video_b64 = base64.b64encode(f.read()).decode("utf-8")
        os.remove(tmp_path)
        torch.cuda.empty_cache()
        return video_b64


# =====================================================================
# MOTOR: WAN 2.2 I2V A14B MoE (FP8 + LIGHTNING 4P + LORAS EN LOW-NOISE)
# =====================================================================
WAN22_REPO = "Wan-AI/Wan2.2-I2V-A14B-Diffusers"
WAN22_LIGHTNING_REPO = "lightx2v/Wan2.2-Lightning"
WAN22_LIGHTNING_SUB = "Wan2.2-I2V-A14B-4steps-lora-rank64-Seko-V1"


def download_wan22_to_volume():
    """Precarga CPU del snapshot + lightning al volumen (evita GPU ociosa)."""
    from huggingface_hub import hf_hub_download, snapshot_download

    wan_cache = f"{VOLUME_PATH}/wan22_a14b"
    os.makedirs(wan_cache, exist_ok=True)
    marker = f"{wan_cache}/.ready"
    if not os.path.exists(marker):
        snapshot_download(repo_id=WAN22_REPO, local_dir=wan_cache)
        with open(marker, "w") as f:
            f.write("ok")
    lightning_dir = f"{VOLUME_PATH}/wan22_lightning"
    os.makedirs(lightning_dir, exist_ok=True)
    for fname in ("high_noise_model.safetensors", "low_noise_model.safetensors"):
        target = f"{lightning_dir}/{WAN22_LIGHTNING_SUB}/{fname}"
        if not os.path.exists(target):
            hf_hub_download(
                repo_id=WAN22_LIGHTNING_REPO,
                filename=f"{WAN22_LIGHTNING_SUB}/{fname}",
                local_dir=lightning_dir,
            )
    vol.commit()
    return "ok"


@app.function(volumes={VOLUME_PATH: vol}, timeout=7200, cpu=2.0)
def preload_wan22():
    """Precargar con `modal run backend/modal_app.py::preload_wan22`."""
    return download_wan22_to_volume()


@app.cls(
    gpu="A100-80GB",
    volumes={VOLUME_PATH: vol},
    scaledown_window=300,
    timeout=900,
    retries=1,
)
class VideoEngine22(VideoCore):
    @modal.enter()
    def setup(self):
        import torch
        from diffusers import (
            AutoencoderKLWan,
            WanImageToVideoPipeline,
            WanTransformer3DModel,
        )
        try:
            _job_progress_dict().put(
                "video_engine_boot",
                {"state": "loading", "t": time.time()},
            )
        except Exception:
            pass

        download_wan22_to_volume()
        wan_cache = f"{VOLUME_PATH}/wan22_a14b"
        lightning_dir = f"{VOLUME_PATH}/wan22_lightning"
        self.lora_dir = f"{VOLUME_PATH}/wan_loras"
        os.makedirs(self.lora_dir, exist_ok=True)
        self._scan_loras()
        self._setup_rife()

        # int8 weight-only: ~28GB los dos expertos vs ~56GB en bf16.
        # Cuantizar en GPU (no CPU): el absmax+rounding de 28B parametros
        # es trabajo de bandwidth — la A100 lo hace ordenes de magnitud
        # mas rapido. Secuencia por experto para acotar el pico de VRAM:
        # bf16(28) + int8(14) por experto, quedando ~56GB de pico total.
        from torchao.quantization import int8_weight_only, quantize_

        transformer = WanTransformer3DModel.from_pretrained(
            wan_cache,
            subfolder="transformer",
            torch_dtype=torch.bfloat16,
            local_files_only=True,
        )
        transformer.to("cuda")
        quantize_(transformer, int8_weight_only())
        torch.cuda.empty_cache()
        print("experto high cuantizado int8 en gpu")

        transformer_2 = WanTransformer3DModel.from_pretrained(
            wan_cache,
            subfolder="transformer_2",
            torch_dtype=torch.bfloat16,
            local_files_only=True,
        )
        transformer_2.to("cuda")
        quantize_(transformer_2, int8_weight_only())
        torch.cuda.empty_cache()
        print("experto low cuantizado int8 en gpu")
        vae = AutoencoderKLWan.from_pretrained(
            wan_cache,
            subfolder="vae",
            torch_dtype=torch.float32,
            local_files_only=True,
        )
        # Wan 2.2 elimino el CLIP image encoder de 2.1: el condicionamiento
        # I2V es solo por VAE. No cargar image_encoder (el repo no lo trae).
        self.pipe = WanImageToVideoPipeline.from_pretrained(
            wan_cache,
            transformer=transformer,
            transformer_2=transformer_2,
            vae=vae,
            torch_dtype=torch.bfloat16,
            local_files_only=True,
        )
        self.pipe.boundary_ratio = 0.9
        self.pipe.vae.enable_tiling()
        self.pipe.to("cuda")

        # Lightning 4-step siempre activo: high al transformer,
        # low al transformer_2. Es la aceleracion, no un LoRA opcional.
        ltn_dir = f"{lightning_dir}/{WAN22_LIGHTNING_SUB}"
        self.pipe.load_lora_weights(
            f"{ltn_dir}/high_noise_model.safetensors",
            adapter_name="ltn_high",
        )
        self.pipe.load_lora_weights(
            f"{ltn_dir}/low_noise_model.safetensors",
            adapter_name="ltn_low",
            load_into_transformer_2=True,
        )
        self.pipe.set_adapters(
            ["ltn_high", "ltn_low"], adapter_weights=[1.0, 1.0]
        )
        self.current_loaded_lora = None
        self._setup_pose()
        print("Wan 2.2 A14B fp8 + lightning listo")

    def _adapter_names_for(self, lora_id):
        if not lora_id:
            return []
        if lora_id in WAN22_NATIVE_LORAS:
            return [f"{lora_id}__h", f"{lora_id}__l"]
        return [lora_id]

    def _adapter_present(self, name):
        # diffusers >=0.30: get_list_adapters() -> {componente: [nombres]}
        try:
            for names in self.pipe.get_list_adapters().values():
                if name in names:
                    return True
        except Exception:
            pass
        return False

    def _load_one_lora(self, lora_id):
        # Carga un lora (par nativo o single 2.1) sin tocar adapters ajenos.
        # Idempotente: si ya esta inyectado no se recarga (recargar con el
        # mismo nombre lanza "already in use" y deja estado inconsistente).
        try:
            if lora_id in WAN22_NATIVE_LORAS:
                if self._adapter_present(
                    f"{lora_id}__h"
                ) and self._adapter_present(f"{lora_id}__l"):
                    return True
                pair = self._ensure_native_pair(lora_id)
                if not pair:
                    return False
                if not self._adapter_present(f"{lora_id}__h"):
                    self.pipe.load_lora_weights(
                        pair["high"], adapter_name=f"{lora_id}__h"
                    )
                if not self._adapter_present(f"{lora_id}__l"):
                    self.pipe.load_lora_weights(
                        pair["low"],
                        adapter_name=f"{lora_id}__l",
                        load_into_transformer_2=True,
                    )
                return True
            if self._adapter_present(lora_id):
                return True
            lpath = self._ensure_lora_path(lora_id)
            if lpath and os.path.exists(lpath):
                self.pipe.load_lora_weights(
                    lpath,
                    adapter_name=lora_id,
                    load_into_transformer_2=True,
                )
                return True
        except Exception as e:
            print(f"wan22 load lora warn {lora_id}: {e}")
        return False

    def _activate_lora(self, lora_id, scale):
        # Stacking: con stack_general el potenciador anatomico general
        # convive con el lora de accion (patron recomendado comunidad).
        specs = []
        if lora_id:
            specs.append((lora_id, scale))
            if (
                getattr(self, "_stack_general", False)
                and lora_id != "nsfw22_general"
                and lora_id in WAN22_NATIVE_LORAS
            ):
                specs.append(("nsfw22_general", 0.5))
        # NUNCA borrar adapters: delete_adapters sobre pesos cuantizados
        # torchao reconstruye capas y puede dejar tensores en CPU (crash
        # "two devices" en el primer forward del experto afectado). Los
        # adapters pesan poco (~150MB); set_adapters decide los activos y
        # los inactivos simplemente no entran en la lista.
        wanted = {lid for lid, _ in specs}
        loaded_set = getattr(self, "_loaded_lora_ids", set())
        final_loaded = set(loaded_set & wanted)
        for lid, _sc in specs:
            if lid in final_loaded:
                continue
            if self._load_one_lora(lid):
                final_loaded.add(lid)
        self._loaded_lora_ids = final_loaded
        self.current_loaded_lora = (
            lora_id if lora_id in final_loaded else None
        )
        scale_map = dict(specs)
        self._active_scales = {
            lid: scale_map.get(lid, scale) for lid in final_loaded
        }
        self._apply_adapter_scales()

    def _apply_adapter_scales(self):
        names = ["ltn_high", "ltn_low"]
        weights = [1.0, 1.0]
        for lid in getattr(self, "_loaded_lora_ids", set()):
            sc = self._active_scales.get(lid, 1.0)
            for name in self._adapter_names_for(lid):
                names.append(name)
                weights.append(sc)
        try:
            self.pipe.set_adapters(names, adapter_weights=weights)
        except Exception as e:
            print(f"wan22 adapters warn: {e}")

    def _set_chain_lora_scale(self, lora_id, scale):
        if lora_id and lora_id in getattr(self, "_active_scales", {}):
            self._active_scales[lora_id] = scale
        self._apply_adapter_scales()

    def _target_dimensions(self, orig_img, payload):
        hd = bool(payload.get("hd"))
        if orig_img.width >= orig_img.height:
            return (1280, 720) if hd else (832, 480)
        return (720, 1280) if hd else (480, 832)

    @modal.method()
    def warmup(self):
        return super().warmup()

    @modal.method()
    def generate_video(self, payload: dict) -> str:
        return super().generate_video(payload)


# =====================================================================
# ENRUTADOR WEB CON COLA ASÍNCRONA (CERO ERRORES "LOAD FAILED")
# =====================================================================
@app.function(timeout=600)
@modal.asgi_app()
def api():
    from fastapi import FastAPI, HTTPException, Request
    from fastapi.middleware.cors import CORSMiddleware

    web = FastAPI(
        title="Estudio IA - Wan 2.1 Video Async Queue"
    )
    web.add_middleware(
        CORSMiddleware,
        allow_origins=["*"],
        allow_methods=["*"],
        allow_headers=["*"],
    )

    @web.get("/sdapi/v1/sd-models")
    async def list_models():
        return [
            {
                "title": "Wan 2.1 I2V Lightning Video",
                "model_name": "Wan21_I2V_Lightning",
            }
        ]

    async def billing_status():
        from decimal import Decimal

        try:
            workspace = modal.Workspace.from_context()
            summary = await workspace.billing.summary.aio()
            credits_used = Decimal("0")
            for name, amount in (summary.adjustments or {}).items():
                if "credit" in str(name).lower():
                    credits_used += max(Decimal("0"), -amount)

            billed_cost = max(Decimal("0"), summary.billed_cost)
            used_usd = credits_used + billed_cost
            budget_usd = Decimal(str(MODAL_CREDIT_BUDGET_USD))
            min_usd = Decimal(str(MIN_GENERATION_CREDIT_USD))
            remaining_usd = max(Decimal("0"), budget_usd - used_usd)

            return {
                "ok": True,
                "can_generate": remaining_usd >= min_usd,
                "remaining_usd": float(remaining_usd),
                "used_usd": float(used_usd),
                "metered_cost_usd": float(summary.metered_cost),
                "billed_cost_usd": float(summary.billed_cost),
                "credit_budget_usd": float(budget_usd),
                "min_credit_usd": float(min_usd),
                "summary_start": summary.start.isoformat(),
                "summary_end": summary.end.isoformat(),
            }
        except Exception as e:
            return {
                "ok": False,
                "can_generate": False,
                "error": str(e),
                "message": "No se pudo consultar el saldo del workspace.",
            }

    async def require_generation_credit():
        status = await billing_status()
        if status.get("can_generate") is not True:
            detail = status.get("message") or (
                "Créditos insuficientes en Modal para iniciar la generación."
            )
            raise HTTPException(status_code=402, detail=detail)

    @web.get("/sdapi/v1/billing-status")
    async def get_billing_status():
        return await billing_status()

    @web.post("/sdapi/v1/job/submit")
    async def submit_async_job(req: Request):
        try:
            await require_generation_credit()
            payload = await req.json()
            media_type = "video"
            client_job_id = str(payload.get("client_job_id") or "")[:128]
            progress_d = None
            if client_job_id:
                try:
                    progress_d = _job_progress_dict()
                    existing = await progress_d.get.aio(
                        f"cjob:{client_job_id}"
                    )
                except Exception:
                    existing = None
                if isinstance(existing, dict) and existing.get("call_id"):
                    prior_media = existing.get("media_type") or media_type
                    return {
                        "call_id": existing["call_id"],
                        "media_type": prior_media,
                        "status": "processing",
                        "deduplicated": True,
                    }
            call = await VideoEngine22().generate_video.spawn.aio(payload)
            if client_job_id and progress_d is not None:
                try:
                    await progress_d.put.aio(
                        f"cjob:{client_job_id}",
                        {
                            "call_id": call.object_id,
                            "media_type": media_type,
                        },
                    )
                except Exception:
                    pass
            return {
                "call_id": call.object_id,
                "media_type": media_type,
                "status": "processing",
            }
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    @web.get("/sdapi/v1/video/warm")
    async def video_warm():
        """
        Ping de calentamiento del motor de video.
        - Si una llamada warmup sigue en cola, no se duplica (evita que
          Modal escale varios contenedores A100).
        - Si ya terminó, se lanza una nueva para comprobar que el
          contenedor sigue vivo (una ejecución instantánea = GPU lista).
        """
        d = None
        try:
            d = _job_progress_dict()
            cid = await d.get.aio("_video_warm_call")
        except Exception:
            cid = None

        if cid:
            fc = modal.FunctionCall.from_id(cid)
            try:
                await fc.get.aio(timeout=0)
            except TimeoutError:
                return {"ready": False, "booting": True}
            except Exception:
                try:
                    if d is not None:
                        await d.pop.aio("_video_warm_call")
                except Exception:
                    pass

        call = await VideoEngine22().warmup.spawn.aio()
        try:
            if d is not None:
                await d.put.aio("_video_warm_call", call.object_id)
        except Exception:
            pass
        try:
            await call.get.aio(timeout=2.0)
            return {"ready": True}
        except TimeoutError:
            return {"ready": False, "booting": True}
        except Exception as e:
            return {"ready": False, "booting": True, "error": str(e)}

    @web.get("/sdapi/v1/job/status/{call_id}")
    async def get_async_job_status(call_id: str, media_type: str = "image"):
        fc = modal.FunctionCall.from_id(call_id)
        try:
            result_b64 = await fc.get.aio(timeout=0)
        except TimeoutError:
            progress = None
            try:
                d = _job_progress_dict()
                progress = await d.get.aio(f"job:{call_id}")
                if progress is None and media_type == "video":
                    boot = await d.get.aio("video_engine_boot") or {}
                    boot_age = time.time() - float(boot.get("t") or 0)
                    if boot.get("state") == "loading" and boot_age < 1200:
                        progress = {"phase": "setup"}
                    else:
                        progress = {"phase": "queued"}
            except Exception:
                pass
            resp = {"status": "processing"}
            if progress:
                resp["progress"] = progress
            return resp
        except Exception as e:
            try:
                await _job_progress_dict().pop.aio(f"job:{call_id}")
            except Exception:
                pass
            return {"status": "failed", "error": str(e)}

        try:
            await _job_progress_dict().pop.aio(f"job:{call_id}")
        except Exception:
            pass

        if media_type == "video":
            return {
                "status": "completed",
                "video": result_b64,
                "media_type": "video/mp4",
            }
        return {
            "status": "completed",
            "images": [result_b64],
            "media_type": "image/png",
        }


    @web.post("/sdapi/v1/img2vid")
    async def img2vid_endpoint(req: Request):
        try:
            await require_generation_credit()
            payload = await req.json()
            b64_mp4 = await VideoEngine22().generate_video.remote.aio(payload)
            return {"video": b64_mp4, "media_type": "video/mp4"}
        except HTTPException:
            raise
        except Exception as e:
            raise HTTPException(status_code=500, detail=str(e))

    return web
