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
