# StudioAi — reglas del proyecto

La app genera **solo video** con **Wan 2.2 I2V A14B** (MoE) en Modal.com.
Migrado desde Wan 2.1 en diciembre 2026 tras validación A/B en dev
(`pruebas/wan22-validacion/`).

## Arquitectura del motor

- `VideoCore`: toda la lógica de generación compartida (cadenas,
  body_only, RIFE, seeds). Clase Python plana — las clases de Modal NO
  pueden heredar de otra clase decorada con `@app.cls` (error
  "Class _Cls has no constructor").
- `VideoEngine22(VideoCore)`: clase Modal delgada. Setup: expertos
  high/low noise cuantizados **fp8 weight-only con torchao** (API
  funcional `quantize_` — TorchAoConfig de diffusers 0.38 exige
  torchao>=0.15 incompatible con torch 2.6).
- Lightning 4-step (lightx2v Seko-V1) SIEMPRE activo: high al
  transformer, low al transformer_2 con `load_into_transformer_2=True`.
  Nunca descargarlo en `_activate_lora` — por eso el routing de adapters
  pasa por `_set_chain_lora_scale` y no por `set_adapters` directo.
- LoRAs NSFW de Wan 2.1 cargan SOLO en el experto low-noise
  (transformer_2) — consenso de comunidad, validado con str1p.
- **Wan 2.2 no tiene image_encoder CLIP** (VAE-only) — no cargarlo.
- steps=4 es lo nativo de Lightning. 6 pasos "sobre-cocina" el LoRA y
  produce piel plástica/pálida — validado empíricamente.
- 81 frames (5s) es el óptimo de entrenamiento de Wan 2.2. Videos más
  largos se encadenan (método oficial de la comunidad).
- RIFE 2x a 32fps es estándar de comunidad; los frames interpolados se
  pasan a `export_to_video` como PIL — NUNCA pre-convertir a uint8
  (causa inversión de color por overflow).

## Versionado

- Al hacer commit y push de cambios, actualizar también el número de
  versión visible en `index.html` (badge `vX.Y` junto al título
  "Studio AI").

## Comandos útiles

- Verificación JS: `node --check js/<archivo>.js`
- Lint Python: `flake8 backend/modal_app.py --select E501`
- Deploy producción: `modal deploy backend/modal_app.py`
- Deploy desarrollo (app aislado, no toca prod):
  `STUDIO_APP_NAME=estudio-ia-serverless-dev modal deploy backend/modal_app.py`
- Precarga CPU del modelo al volumen (evita boot lento en volumen nuevo):
  `modal run backend/modal_app.py::preload_wan22`
- Endpoint prod: `https://leoonardo170--estudio-ia-serverless-api.us-east.modal.run`
- Endpoint dev: `https://leoonardo170--estudio-ia-serverless-dev-api.us-east.modal.run`

## Reglas de video (vigentes)

- El rostro debe quedar intacto. `body_only` en presets de
  undress/acción-corporal protege la cara a nivel de prompt (Wan I2V
  regenera todos los frames completos — no es inpainting; la protección
  no es garantía absoluta en cadenas largas).
- Prohibido superponer/encolar otra imagen sobre el resultado
  (sin face-lock, sin composite de cara). Se rechazó por verse falso.
- Los prompts deben ser genéricos: NO describir accesorios concretos
  porque el modelo los inventa mal y no funciona para otras fotos.
- No mover seed, steps, CFG, scheduler ni modelo sin justificación
  explícita. Seeds válidas: 3, 5, 31, 37, 47 (37 = ganadora actual).
  Si el payload no trae seed, el backend usa una aleatoria.
- No usar presets cuya mecánica cruce la cara (ropa por encima de la
  cabeza, mano sobre el lente).
- Cadena cara-segura para undress total: `tittydrop` → `before_after`.
- Consultar `/sdapi/v1/billing-status` antes y después de cada prueba
  y registrar el coste. Presupuesto de experimentación: ~$2 por fase.
- Pruebas siempre contra el endpoint **dev**; prod solo cuando el
  usuario apruebe el resultado.

## Organización de pruebas

- Cada prueba/tanda nueva va en una subcarpeta de `pruebas/` con nombre
  descriptivo; no mezclar resultados en la raíz. La carpeta raíz
  conserva `reference.JPG`.
- Nombrar archivos con el patrón `<motor>_<test>_<seed>.<ext>`.

## Aprendizajes Wan 2.2 (sesión dic 2026, v4.7)

- **Cuantización int8 SIEMPRE en GPU, nunca CPU**: transferir cada
  experto bf16 a cuda y luego `quantize_`. En CPU tardaba ~100s+ de los
  ~200s de boot; en GPU el boot total es ~109s. Pico VRAM ~56GB durante
  el proceso (cabe en A100-80GB cuantizando un experto a la vez).
- **GPU memory snapshots de Modal NO sirven aquí**: documentado que no
  aceleran boots storage-bound (restauran desde el mismo filesystem de
  volúmenes). Probado: 205s sin mejora. No reintentar.
- **Scheduler oficial lightning**: FlowMatchEulerDiscreteScheduler
  shift=5.0, cfg 1, steps 4. El UniPC/shift-3 del repo es para
  inferencia de 20+ pasos y causa el movimiento lento conocido de
  lightning I2V.
- **Prompts de acción con inmediatez**: en videos de 5s con lightning,
  prohibido "slowly/gently/starts...then" — la acción no completa. Usar
  "immediately/right away/within the first moments". Verificado: undress
  completo en el segundo ~2.5.
- **body_only nunca debe decir "do not add new facial features"**: eso
  bloquea la aparición de parejas en escenas de acción. El sufijo actual
  protege solo la cara de ella.
- **Stacking**: `payload.stack_general=true` activa nsfw22_general(0.5)
  junto al LoRA de acción nativo. Maquinaria multi-adapter en
  `_activate_lora` de VideoEngine22 (`_loaded_lora_ids`, `_active_scales`).
- **scaledown_window=300** deliberado: con 60s las sesiones iterativas
  rebooteaban a mitad (ver video + pensar seed > 1min).
- **Nativos 2.2 en pares high/low**: high→transformer, low→transformer_2,
  descargados bajo demanda al volumen. `nsfw22_missionary` mezcla autores
  (best-effort documentado en el registro).
- **Sufijo body_only de CADENAS ≠ el de video simple**: el path de
  cadenas tenia la version vieja ("do not add new facial features",
  camera lock, "animate only torso") que vetaba parejas, zoom-out y
  accion de escena — raiz del misionero flojo. Corregido en v5.1:
  la cadena solo protege la cara de ella. Cualquier cambio futuro de
  sufijos debe aplicarse a AMBOS paths (linea ~1194 y ~1275).
- **LoRAs con trigger documentado deben llevarlo en el prompt**:
  redflagcitymayor missionary = "A naked man and a naked woman having
  sex. He thrusts his penis in and out of her vagina." Revisar README
  del autor antes de registrar un LoRA nuevo.
- **videoDurationBox**: cualquier cambio de UI debe verificar que los
  controles realmente se muestren — estuvo oculto (hidden sin unhide)
  durante semanas sin que nadie generara a 10/20s ni viera el toggle HD.
