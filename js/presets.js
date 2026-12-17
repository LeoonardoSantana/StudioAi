/**
 * Configuración global y catálogo de Presets para Estudio IA.
 * Motor: Wan 2.2 I2V A14B Lightning 4-step + LoRAs (cola asíncrona).
 * App solo-video: la foto subida se anima directamente con el preset elegido.
 */
(function (global) {
    'use strict';
    const StudioAI = (global.StudioAI = global.StudioAI || {});
    const POSE_PRESERVE_NEGATIVE =
        'different pose, changed pose, altered body position, moved arms, moved legs, changed camera angle, zoomed crop, changed framing';
    const ANATOMY_NEGATIVE =
        'bad anatomy, extra limbs, extra fingers, missing fingers, deformed hands, distorted torso, extra breasts, cut arms, camera, phone, tripod, object in hands, holding object, device, prop, blurry, lowres, worst quality, low quality, watermark, signature';
    const DEFAULT_NEGATIVE_PROMPT = `${POSE_PRESERVE_NEGATIVE}, ${ANATOMY_NEGATIVE}`;
    const WAN_NEGATIVE_PROMPT =
        'lowres, blurry, overexposed, worst quality, low quality, deformed, distorted anatomy, morphing face, changing identity, extra limbs, extra fingers, repetitive motion, looping animation, identical repeated frames, frozen, motionless, sudden scene change, camera zoom, camera pan, moving background, watermark, text, changed expression, different facial expression, exaggerated motion, cartoon physics, rubber body, hand covering face, fabric covering face';
    const PRESET_EXAMPLE_BASE = 'assets/presets';
    const DEFAULT_EXAMPLE_BEFORE = [
        'assets/base/base_usuario',
        'pruebas/base_usuario'
    ];
    const VIDEO_DURATIONS = {
        5: { seconds: 5, fps: 16, frames: 80, estimatedGpuTime: '~45 seg (1 segmento Wan)' },
        10: { seconds: 10, fps: 16, frames: 160, estimatedGpuTime: '~90 seg (2 segmentos Wan)' },
        20: { seconds: 20, fps: 16, frames: 320, estimatedGpuTime: '~3 min (4 segmentos Wan)' }
    };
    const PRESETS = [
        // =====================================================================
        // 5 PRESETS DE VIDEO CON LORAS REALES (CÁMARA FIJA)
        // =====================================================================
        {
            id: 'vid-breathing',
            category: 'video',
            mode: 'img2vid',
            loraId: 'str1p',
            name: '1. Quitarse el Top / Striptease Topless',
            badge: 'LoRA: str1p v1',
            beforeDesc: 'Foto en top, bikini o lencería',
            afterDesc: 'Baja la prenda por los hombros mostrando el pecho sin cubrir su rostro (cámara fija)',
            prompt: 'str1p. The woman starts fully clothed and immediately slides her top down within the first moments, past her shoulders and chest instead of pulling it over her head, the fabric moving away from her face and never covering it, revealing her bare breasts. She finishes topless, keeping her exact original facial expression throughout. She stays turned toward the camera the whole time, keeping the same body orientation as the original photo, and ends in a pose very close to her original position. Sexy video, uncensored, static camera, no camera movement. str1p Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            negativePrompt: WAN_NEGATIVE_PROMPT,
            steps: 4,
            cfg: 1.0,
            denoise: 1.0,
            loraScale: 0.85,
            bodyOnly: true,
            themeColor: '#06b6d4',
            motionStyle: 'breathing'
        },
        {
            id: 'vid-camera',
            category: 'video',
            mode: 'img2vid',
            loraId: 'tittydrop',
            name: '2. Descubrir Pecho / Titty Drop +18',
            badge: 'LoRA: TittyDrop I2V',
            beforeDesc: 'Foto con blusa o sostén',
            afterDesc: 'Baja su top hasta la cintura dejando el pecho totalmente descubierto (cámara fija)',
            prompt: 'tittydrop. The woman immediately slides the straps of her top off her shoulders right away and pulls the top down past her chest within the first moments, letting her bare breasts drop out naturally with realistic bounce and physics, then quickly keeps pulling the top down to her waist, completely topless before the halfway point with her breasts fully bare and no fabric covering her chest. She keeps her exact original facial expression throughout, stays turned toward the camera the whole time and ends in a pose very close to her original position. Static camera, no zoom, realistic skin texture, uncensored. tittydrop Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            negativePrompt: WAN_NEGATIVE_PROMPT,
            steps: 4,
            cfg: 1.0,
            denoise: 1.0,
            loraScale: 0.85,
            bodyOnly: true,
            themeColor: '#6366f1',
            motionStyle: 'wind'
        },
        {
            id: 'vid-wind',
            category: 'video',
            mode: 'img2vid',
            loraId: 'bounce',
            name: '3. Nude Artístico: Rebote y Física Corporal',
            badge: 'LoRA: Action Bounce',
            beforeDesc: 'Foto desnuda o en lencería',
            afterDesc: 'Movimiento rítmico del cuerpo y rebote natural de pecho sin mover cámara',
            prompt: 'bounce. A nude woman immediately starts moving right away, shifting her hips with subtle realistic soft-body physics, keeping her exact original facial expression, static camera, locked tripod shot, realistic skin detail, uncensored. bounce Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            negativePrompt: WAN_NEGATIVE_PROMPT,
            steps: 4,
            cfg: 1.0,
            denoise: 1.0,
            loraScale: 0.70,
            bodyOnly: true,
            themeColor: '#14b8a6',
            motionStyle: 'loop'
        },
        {
            id: 'vid-loop',
            category: 'video',
            mode: 'img2vid',
            loraId: 'boob_grab',
            name: '4. Nude Artístico: Caricia Sensual de Pecho',
            badge: 'LoRA: Fondling I2V',
            beforeDesc: 'Foto en topless o lencería',
            afterDesc: 'Acaricia y sostiene su pecho con expresión sensual manteniendo cámara fija',
            prompt: 'boob_grab. A pretty woman stays turned toward the camera throughout, keeping the same body orientation as the original photo, never turning her back. She immediately starts caressing her bare breasts right away, teasing gentle squeezing motions, biting her lower lip with half-closed eyes, keeping her original face identity and expression, seductive slow motion, ending in a pose very close to her original position by the last frame, static camera, no camera movement, realistic skin pores and lighting, uncensored. boob_grab Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            negativePrompt: WAN_NEGATIVE_PROMPT,
            steps: 4,
            cfg: 1.0,
            denoise: 1.0,
            loraScale: 0.85,
            themeColor: '#f43f5e',
            motionStyle: 'breathing'
        },
        {
            id: 'vid-chain-nude-bounce',
            category: 'video',
            mode: 'img2vid',
            loraId: null,
            name: '5. Topless + Rebote Natural (Cadena 10s)',
            badge: 'Cadena: TittyDrop → Bounce',
            beforeDesc: 'Foto con top o blusa',
            afterDesc: 'Primero levanta su top sin tocar la cara y luego rebote natural suave — video único fluido',
            prompt: 'undress then gentle natural bounce',
            chain: [
                {
                    loraId: 'tittydrop',
                    loraScale: 0.85,
                    prompt: 'tittydrop. The woman immediately slides the straps of her top off her shoulders right away and pulls the top down past her chest within the first moments, letting her bare breasts drop out naturally with realistic bounce and physics, then quickly keeps pulling the top down to her waist, completely topless before the halfway point with her breasts fully bare and no fabric covering her chest. She keeps her exact original facial expression throughout, stays turned toward the camera the whole time and ends in a pose very close to her original position. Static camera, no zoom, realistic skin texture, uncensored. tittydrop Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.'
                },
                {
                    loraId: 'bounce',
                    loraScale: 0.70,
                    prompt: 'bounce. A nude woman immediately starts moving right away, shifting her hips with subtle realistic soft-body physics, keeping her exact original facial expression, static camera, locked tripod shot, realistic skin detail, uncensored. bounce Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.'
                }
            ],
            negativePrompt: WAN_NEGATIVE_PROMPT,
            steps: 4,
            cfg: 1.0,
            denoise: 1.0,
            loraScale: 0.85,
            bodyOnly: true,
            themeColor: '#d946ef',
            motionStyle: 'loop'
        },
        {
            id: 'vid-chain-nude-fondle',
            category: 'video',
            mode: 'img2vid',
            loraId: null,
            name: '6. Topless + Caricia Sensual (Cadena 10s)',
            badge: 'Cadena: TittyDrop → Fondle',
            beforeDesc: 'Foto con top o blusa',
            afterDesc: 'Primero levanta su top sin tocar la cara y luego caricia sensual — video único fluido',
            prompt: 'undress then sensual breast caress',
            chain: [
                {
                    loraId: 'tittydrop',
                    loraScale: 0.85,
                    prompt: 'tittydrop. The woman immediately slides the straps of her top off her shoulders right away and pulls the top down past her chest within the first moments, letting her bare breasts drop out naturally with realistic bounce and physics, then quickly keeps pulling the top down to her waist, completely topless before the halfway point with her breasts fully bare and no fabric covering her chest. She keeps her exact original facial expression throughout, stays turned toward the camera the whole time and ends in a pose very close to her original position. Static camera, no zoom, realistic skin texture, uncensored. tittydrop Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.'
                },
                {
                    loraId: 'boob_grab',
                    loraScale: 0.85,
                    prompt: 'boob_grab. A pretty woman stays turned toward the camera throughout, keeping the same body orientation as the original photo, never turning her back. She immediately starts caressing her bare breasts right away, teasing gentle squeezing motions, biting her lower lip with half-closed eyes, keeping her original face identity and expression, seductive slow motion, ending in a pose very close to her original position by the last frame, static camera, no camera movement, realistic skin pores and lighting, uncensored. boob_grab Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.'
                }
            ],
            negativePrompt: WAN_NEGATIVE_PROMPT,
            steps: 4,
            cfg: 1.0,
            denoise: 1.0,
            loraScale: 0.85,
            bodyOnly: true,
            themeColor: '#f43f5e',
            motionStyle: 'breathing'
        },
        {
            id: 'vid-chain-full-strip',
            category: 'video',
            mode: 'img2vid',
            loraId: null,
            name: '7. Topless Total (Cadena 10s)',
            badge: 'Cadena: TittyDrop → Sin Prenda',
            beforeDesc: 'Foto con top o blusa',
            afterDesc: 'Levanta su top y luego la prenda desaparece del todo — video único fluido',
            prompt: 'reveal breasts then remove top completely',
            chain: [
                {
                    loraId: 'tittydrop',
                    loraScale: 0.85,
                    prompt: 'tittydrop. The woman immediately pulls her top up within the first moments to reveal her bare breasts, lets them drop naturally with realistic bounce and physics, keeping her exact original facial expression throughout. She stays turned toward the camera the whole time and ends in a pose very close to her original position. Static camera, no zoom, realistic skin texture, uncensored. tittydrop Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.'
                },
                {
                    loraId: 'before_after',
                    loraScale: 0.70,
                    prompt: 'before and after transformation. The bunched fabric gathered at her neck and chest quickly disappears completely right away, she ends fully topless with her breasts completely bare and no clothing on her torso, keeping the same pose, the same framing and her exact original facial expression. She stays turned toward the camera the whole time and ends in a pose very close to her original position. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.'
                }
            ],
            negativePrompt: WAN_NEGATIVE_PROMPT,
            steps: 4,
            cfg: 1.0,
            denoise: 1.0,
            loraScale: 0.85,
            bodyOnly: true,
            themeColor: '#14b8a6',
            motionStyle: 'turn'
        },
    ];
    // =====================================================================
    // PRESETS EXTRA DE VIDEO — GENERADOS DESDE LA BIBLIOTECA
    // DE LORAS DEL BACKEND. Formato compacto: se expanden con los defaults.
    // =====================================================================
    const VIDEO_LORA_DEFAULTS = {
        category: 'video',
        mode: 'img2vid',
        negativePrompt: WAN_NEGATIVE_PROMPT,
        steps: 4,
        cfg: 1.0,
        denoise: 1.0,
        loraScale: 0.85
    };
    const EXTRA_VIDEO_PRESETS = [
        {
            id: 'vid-outfit-change', loraId: 'outfit_change',
            name: 'Cambio Súbito de Outfit', badge: 'LoRA: Outfit Change',
            beforeDesc: 'Foto con cualquier ropa',
            afterDesc: 'Cambia de outfit de golpe a mitad del video (cámara fija)',
            prompt: 'The woman is posing for the camera in her outfit, then a sudden outfit change into sexy black lace lingerie right away within the first moments, she keeps posing and smiling naturally. She stays turned toward the camera the whole time and ends in a pose very close to her original position. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#8b5cf6', motionStyle: 'turn',
            bodyOnly: true,
        },
        {
            id: 'vid-pulldown', loraId: 'pulldown_shura',
            name: 'Bajarse la Ropa +18', badge: 'LoRA: Pull-down',
            beforeDesc: 'Foto con top o blusa',
            afterDesc: 'Baja su top por debajo del pecho sin que la tela toque su rostro',
            prompt: 'The woman immediately pulls her top down below her chest right away, sliding the straps off her shoulders and revealing her bare breasts within the first moments, the fabric slides downward away from her face, never covering it. Her face stays identical and untouched, keeping her exact original facial expression. She stays turned toward the camera the whole time and ends in a pose very close to her original position. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#f97316', motionStyle: 'turn',
            bodyOnly: true,
        },
        {
            id: 'vid-before-after', loraId: 'before_after',
            name: 'Antes y Después: Desnuda +18', badge: 'LoRA: Before/After',
            beforeDesc: 'Foto con ropa normal',
            afterDesc: 'Transición directa de vestida a desnuda en la misma pose',
            prompt: 'before and after transformation, person wears casual clothes. The woman starts fully clothed, then quickly transforms to completely nude right away in the exact same pose and background, bare breasts and vulva visible keeping her exact original facial expression. She stays turned toward the camera the whole time and ends in a pose very close to her original position. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#0ea5e9', motionStyle: 'turn',
            bodyOnly: true,
        },
        {
            id: 'vid-tittydrop-t2v', loraId: 'tittydrop_t2v',
            name: 'Titty Drop Alternativo +18', badge: 'LoRA: TittyDrop v2',
            beforeDesc: 'Foto con blusa o sostén',
            afterDesc: 'Revela el pecho con caída natural (versión alternativa)',
            prompt: 'The woman immediately lifts her top right away to reveal her bare breasts within the first moments, letting them drop naturally with realistic bounce. She keeps her exact original facial expression, stays turned toward the camera the whole time, and ends in a pose very close to her original position. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#6366f1', motionStyle: 'wind',
            bodyOnly: true,
        },
                                {
            id: 'vid-orgasm', loraId: 'orgasm_i2v',
            name: 'Orgasmo Intenso +18', badge: 'LoRA: Orgasm I2V',
            beforeDesc: 'Foto desnuda o en acto',
            afterDesc: 'Expresión de orgasmo con temblor corporal',
            prompt: 'The woman immediately experiences an intense orgasm from the first moments, her body trembling, back arching, moaning with an expression of pure ecstasy. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#e11d48', motionStyle: 'breathing'
        },
                        {
            id: 'vid-orgasm-t2v', loraId: 'orgasm_t2v',
            name: 'Orgasmo Alternativo +18', badge: 'LoRA: Orgasm v2 T2V',
            beforeDesc: 'Foto desnuda',
            afterDesc: 'Variante de orgasmo entrenada en T2V',
            prompt: 'Intense orgasm right away, the woman moaning loudly from the first moments, body shaking with waves of pleasure, eyes rolling. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#9f1239', motionStyle: 'breathing'
        },
                        {
            id: 'vid-squirt', loraId: 'squirt_i2v',
            name: 'Squirting +18', badge: 'LoRA: Squirt I2V',
            beforeDesc: 'Foto desnuda',
            afterDesc: 'Eyaculación femenina durante el clímax',
            prompt: 'The woman immediately masturbating intensely right away, then squirting during orgasm, body convulsing with pleasure. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#06b6d4', motionStyle: 'loop'
        },
        {
            id: 'vid-jelly-hips', loraId: 'jelly_hips',
            name: 'Caderas con Física Suave', badge: 'LoRA: Jelly Hips',
            beforeDesc: 'Foto de pie o de cuerpo completo',
            afterDesc: 'Mueve las caderas con rebote suave de piel',
            prompt: 'The woman standing and immediately swaying her hips side to side right away with soft body jiggle physics, seductive slow dance, bare skin moving naturally. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#14b8a6', motionStyle: 'loop'
        },
        {
            id: 'vid-fingering', loraId: 'fingering',
            name: 'Masturbación con Dedos +18', badge: 'LoRA: Fingering I2V',
            beforeDesc: 'Foto desnuda o semidesnuda',
            afterDesc: 'Se toca íntimamente con expresión de placer',
            prompt: 'The woman immediately pleasuring herself right away, hand between her legs fingering, moaning with closed eyes, sensual solo motion. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#f472b6', motionStyle: 'breathing'
        },
                {
            id: 'vid-solo-fem', loraId: 'female_masturbation',
            name: 'Masturbación Femenina +18', badge: 'LoRA: Solo Female',
            beforeDesc: 'Foto desnuda o reclinada',
            afterDesc: 'Se masturba sola hasta el clímax',
            prompt: 'The woman immediately masturbating alone right away, fingers circling between her legs, hips moving, eyes half closed with pleasure. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#f0abfc', motionStyle: 'breathing'
        },
                                        {
            id: 'vid-squirt-shura', loraId: 'squirt_shura',
            name: 'Squirting (shura) +18', badge: 'LoRA: Squirt v2',
            beforeDesc: 'Foto desnuda',
            afterDesc: 'Variante de squirting estilo shura',
            prompt: 'The woman immediately masturbating rapidly right away then squirting hard, liquid spraying during climax. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#38bdf8', motionStyle: 'loop'
        },
        {
            id: 'vid-lactate', loraId: 'lactate_shura',
            name: 'Lactancia +18', badge: 'LoRA: Lactating',
            beforeDesc: 'Foto con pecho descubierto',
            afterDesc: 'Los pezones expulsan leche al presionar',
            prompt: 'The woman immediately squeezing her bare breasts right away, milk spraying from her nipples, lactating motion. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#f8fafc', motionStyle: 'breathing'
        },
                {
            id: 'vid-hand-panties', loraId: 'hand_panties',
            name: 'Mano en las Bragas +18', badge: 'LoRA: Hand in Panties',
            beforeDesc: 'Foto con bragas visibles',
            afterDesc: 'Mete la mano dentro de las bragas',
            prompt: 'The woman immediately sliding her hand inside her panties right away, touching herself with sensual motion, biting her lip. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#e879f9', motionStyle: 'breathing'
        },
                                        {
            id: 'vid-ahegao', loraId: 'ahegao',
            name: 'Cara Ahegao +18', badge: 'LoRA: Ahegao',
            beforeDesc: 'Foto de rostro',
            afterDesc: 'Expresión ahegao: ojos en blanco y lengua fuera',
            prompt: 'Ahegao face right away, eyes rolling back within the first moments, tongue sticking out, expression of overwhelming pleasure. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#c084fc', motionStyle: 'breathing'
        },
                                        {
            id: 'vid-two-fingers', loraId: 'two_fingers',
            name: 'Dos Dedos +18', badge: 'LoRA: Two Fingers',
            beforeDesc: 'Foto desnuda',
            afterDesc: 'Penetración con dos dedos',
            prompt: 'Two fingers sliding in and out, fingering motion, wet close-up detail. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#f472b6', motionStyle: 'breathing'
        },
        {
            id: 'vid-genitals', loraId: 'genitals_helper',
            name: 'Detalle Genital +18', badge: 'LoRA: Genitals Helper',
            beforeDesc: 'Cualquier foto del acto',
            afterDesc: 'Mejora el detalle anatómico genital del video',
            prompt: 'Detailed realistic genitals, anatomically correct vulva and penis, close detail, natural motion. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#fda4af', motionStyle: 'breathing'
        },
        {
            id: 'vid-walk-back', loraId: 'walking_back',
            name: 'Caminar de Espaldas', badge: 'LoRA: Walking Back',
            beforeDesc: 'Foto de pie',
            afterDesc: 'Se gira y camina alejándose de espaldas',
            prompt: 'The woman immediately turns around right away and walks away from the camera showing her back, natural walking motion, hips swaying. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#22d3ee', motionStyle: 'turn'
        },
        {
            id: 'vid-dogeza', loraId: 'dogeza',
            name: 'Reverencia Dogeza', badge: 'LoRA: Dogeza',
            beforeDesc: 'Foto de pie o arrodillada',
            afterDesc: 'Se inclina en reverencia profunda',
            prompt: 'The woman immediately kneeling down right away into a deep dogeza bow, forehead to the floor, submissive pose. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#eab308', motionStyle: 'turn'
        },
        {
            id: 'vid-forward-bends', loraId: 'forward_bends',
            name: 'Inclinación con Rebote', badge: 'LoRA: Fwd Bends',
            beforeDesc: 'Foto de pie',
            afterDesc: 'Se inclina al frente con rebote de pecho',
            prompt: 'The woman immediately bending forward repeatedly right away, her breasts bouncing with each bend, playful motion. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#34d399', motionStyle: 'loop'
        },
                {
            id: 'vid-hand-panties-v3', loraId: 'hand_panties_v3',
            name: 'Mano en Bragas v3 +18', badge: 'LoRA: Panties v3',
            beforeDesc: 'Foto con bragas',
            afterDesc: 'Variante v3 de mano dentro de las bragas',
            prompt: 'Her hand immediately slips inside her panties right away rubbing herself, sensual expression. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#d946ef', motionStyle: 'breathing'
        },
        {
            id: 'vid-kiss-you', loraId: 'kiss_you',
            name: 'Beso a la Cámara', badge: 'LoRA: Kiss You',
            beforeDesc: 'Foto de rostro',
            afterDesc: 'Se acerca y besa la lente',
            prompt: 'The woman leans toward the camera and kisses the lens, blowing a kiss, lips close-up. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#f87171', motionStyle: 'breathing'
        },
                {
            id: 'vid-innie', loraId: 'innie_pussy_t2v',
            name: 'Primer Plano Íntimo +18', badge: 'LoRA: Innie T2V',
            beforeDesc: 'Foto con piernas abiertas',
            afterDesc: 'Primer plano detallado de la vulva',
            prompt: 'Close-up of a smooth innie pussy, labia detail, slight natural movement. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
            themeColor: '#fbcfe8', motionStyle: 'breathing'
        }
    ];
    // =====================================================================
    // NATIVOS WAN 2.2 (PARES HIGH/LOW, SECCION PROPIA - NO TOCAR LOS DE ARRIBA)
    // =====================================================================
    const NATIVE22_PRESETS = [
        {
            id: 'vid22-general', loraId: 'nsfw22_general',
            name: 'Escena Explícita Total +18', badge: 'LoRA 2.2: General NSFW',
            beforeDesc: 'Foto desnuda o en lencería explícita',
            afterDesc: 'Escena sexual explícita con anatomía detallada y realista (cámara fija)',
            prompt: 'nsfwsks. The woman engages in explicit sexual behavior, highly detailed realistic anatomy, explicit uncensored content, natural body motion with realistic soft-body physics, sensual expression of pleasure, she keeps her exact original face and identity, soft natural lighting, detailed skin texture, photorealistic, static camera, no camera movement. nsfwsks',
            themeColor: '#f43f5e', motionStyle: 'breathing',
            bodyOnly: true, loraScale: 1.0,
        },
        {
            id: 'vid22-cumshot',
            loraId: null,
            name: 'Final: Cumshot (Cadena 10s) +18', badge: 'Cadena 2.2: Cumshot x2',
            beforeDesc: 'Foto con ropa o desnuda, medio cuerpo ideal',
            afterDesc: 'La escena se vuelve sexual y termina en corrida realista sobre su cuerpo — 10s fluidos',
            prompt: 'sexual buildup then cumshot finish',
            chain: [
                {
                    loraId: 'nsfw22_cumshot',
                    loraScale: 1.0,
                    prompt: 'The woman pulls down her clothes revealing her nude body, then takes an erect penis in her hand and strokes it close to her chest, explicit uncensored, highly detailed realistic anatomy, building arousal on her face, she keeps her exact original face and identity, soft natural lighting, detailed skin texture, photorealistic, static camera, no camera movement'
                },
                {
                    loraId: 'nsfw22_cumshot',
                    loraScale: 1.0,
                    prompt: 'The stroking accelerates and the man ejaculates, realistic semen landing on her chest and body, explicit uncensored cumshot finish, her expression of intense pleasure, highly detailed realistic anatomy and fluids, she keeps her exact original face and identity, soft natural lighting, detailed skin texture, photorealistic, static camera, no camera movement'
                }
            ],
            themeColor: '#f43f5e', motionStyle: 'breathing',
            bodyOnly: true,
        },
        {
            id: 'vid22-missionary',
            loraId: null,
            name: 'Sexo Misionero (Cadena 10s) +18', badge: 'Cadena 2.2: Missionary x2',
            beforeDesc: 'Mejor si ya está acostada o reclinada',
            afterDesc: 'Se recuesta desnuda y el misionero comienza y continúa con ritmo — 10s fluidos',
            prompt: 'lies down nude then missionary sex',
            chain: [
                {
                    loraId: 'nsfw22_missionary',
                    loraScale: 1.0,
                    prompt: 'The woman pulls down her clothes revealing her nude body and reclines back with her legs open, explicit uncensored, highly detailed realistic anatomy, inviting sexual pose, natural sensual motion, she keeps her exact original face and identity, soft natural lighting, detailed skin texture, photorealistic, static camera, no camera movement'
                },
                {
                    loraId: 'nsfw22_missionary',
                    loraScale: 1.0,
                    prompt: 'The woman has vaginal sex in missionary position with a man on top of her, rhythmic thrusting penetration, realistic explicit uncensored anatomy, natural breast motion with each thrust, her expression of intense pleasure, she keeps her exact original face and identity, soft natural lighting, detailed skin texture, photorealistic, static camera, no camera movement'
                }
            ],
            themeColor: '#f43f5e', motionStyle: 'breathing',
            bodyOnly: true,
        },
        {
            id: 'vid22-pov',
            loraId: null,
            name: 'Penetración POV (Cadena 10s) +18', badge: 'Cadena 2.2: POV x2',
            beforeDesc: 'Mejor foto frontal desnuda o semi-desnuda',
            afterDesc: 'Se desnuda abriendo las piernas y la penetración en primera persona comienza — 10s fluidos',
            prompt: 'undresses spreading legs then POV penetration',
            chain: [
                {
                    loraId: 'nsfw22_pov',
                    loraScale: 1.0,
                    prompt: 'The woman pulls down her clothes revealing her completely nude body and opens her legs toward the camera, explicit uncensored, highly detailed realistic anatomy of her vulva, inviting sexual pose, she keeps her exact original face and identity, soft natural lighting, detailed skin texture, photorealistic, static camera, no camera movement'
                },
                {
                    loraId: 'nsfw22_pov',
                    loraScale: 1.0,
                    prompt: 'POV first person view of vaginal penetration with the woman, explicit insertion, rhythmic thrusting motion, highly detailed realistic anatomy, uncensored, her body reacting naturally with each thrust, expression of pleasure, she keeps her exact original face and identity, soft natural lighting, detailed skin texture, photorealistic, static camera, no camera movement'
                }
            ],
            themeColor: '#f43f5e', motionStyle: 'breathing',
            bodyOnly: true,
        },
        {
            id: 'vid22-pulldown', loraId: 'nsfw22_pulldown',
            name: 'Desnudo Total Nativo +18', badge: 'LoRA 2.2: PullDown',
            beforeDesc: 'Foto con cualquier ropa',
            afterDesc: 'Se baja toda la ropa quedando desnuda por completo (cámara fija)',
            prompt: 'The woman immediately and quickly pulls down all her clothes right away, sliding her top and bottom down her body without hesitation, the fabric moving downward away from her face, she is completely nude within the first moments of the video and keeps posing nude, explicit uncensored, highly detailed realistic anatomy, natural sensual motion, her face stays identical and untouched keeping her exact original expression, soft natural lighting, detailed skin texture, photorealistic, static camera, no camera movement',
            themeColor: '#f43f5e', motionStyle: 'turn',
            bodyOnly: true, loraScale: 1.0,
        },
        {
            id: 'vid22-chain-strip-explicit',
            loraId: null,
            name: 'Desnudo → Explícito (Cadena 10s)', badge: 'Cadena 2.2: PullDown + General',
            beforeDesc: 'Foto con cualquier ropa',
            afterDesc: 'Se desnuda por completo y la escena se vuelve sexual explícita — video único fluido de 10s',
            prompt: 'pulls down all clothes then explicit nude scene',
            chain: [
                {
                    loraId: 'nsfw22_pulldown',
                    loraScale: 1.0,
                    prompt: 'The woman immediately and quickly pulls down all her clothes right away, sliding her top and bottom down her body without hesitation, the fabric moving downward away from her face, she is completely nude within the first moments and ends standing still fully nude in a pose very close to her original position, explicit uncensored, highly detailed realistic anatomy, her face stays identical and untouched keeping her exact original expression, soft natural lighting, detailed skin texture, photorealistic, static camera, no camera movement'
                },
                {
                    loraId: 'nsfw22_general',
                    loraScale: 1.0,
                    prompt: 'nsfwsks. Now completely nude, the woman engages in explicit sexual behavior, moving her body sensually and touching herself with growing pleasure, explicit uncensored content, highly detailed realistic anatomy, natural body motion with realistic soft-body physics, she keeps her exact original face and identity, soft natural lighting, detailed skin texture, photorealistic, static camera, no camera movement. nsfwsks'
                }
            ],
            themeColor: '#f43f5e', motionStyle: 'turn',
            bodyOnly: true,
        },
        {
            id: 'vid22-breasts', loraId: 'nsfw22_breasts',
            name: 'Pechos Perfectos +18', badge: 'LoRA 2.2: Big Perky Breasts',
            beforeDesc: 'Foto en top, lencería o desnuda',
            afterDesc: 'Pechos grandes y firmes con física natural de movimiento (cámara fija)',
            prompt: 'The woman with big perky breasts, perfect firm natural breasts moving with realistic soft-body physics, she gently cups and presents her breasts to the camera, sensual motion, highly detailed skin texture, she keeps her exact original face and identity, soft natural lighting, photorealistic, uncensored, static camera, no camera movement',
            themeColor: '#f43f5e', motionStyle: 'breathing',
            bodyOnly: true, loraScale: 1.0,
        },
    ];
    EXTRA_VIDEO_PRESETS.forEach((cfg, idx) => {
        PRESETS.push(Object.assign({}, VIDEO_LORA_DEFAULTS, cfg, {
            name: `${8 + idx}. ${cfg.name}`
        }));
    });
    // Preset final totalmente personalizable (prompt libre + LoRA a elección)
    PRESETS.push(Object.assign({}, VIDEO_LORA_DEFAULTS, {
        id: 'vid-custom',
        loraId: null,
        customLoraSelectable: true,
        name: `${8 + EXTRA_VIDEO_PRESETS.length}. ✨ Personalizado (Prompt Libre)`,
        badge: 'Wan 2.2 Custom',
        beforeDesc: 'Cualquier foto',
        afterDesc: 'Video según tu propio prompt con el LoRA que elijas',
        prompt: 'The woman poses naturally for the camera, gentle sensual movement, looking at the viewer. Static camera, no zoom. Soft natural lighting, detailed skin texture, photorealistic, smooth continuous motion.',
        themeColor: '#facc15',
        motionStyle: 'breathing'
    }));
    // Nativos 2.2: numeracion N1-N5 propia, sin tocar la numeracion existente
    NATIVE22_PRESETS.forEach((cfg, idx) => {
        PRESETS.push(Object.assign({}, VIDEO_LORA_DEFAULTS, cfg, {
            name: `N${idx + 1}. ${cfg.name}`
        }));
    });
    // =====================================================================
    // DESCRIPCIONES, CONSEJOS DE POSE Y CLASIFICACIÓN POR TIPO DE ENTRADA
    // inputType: 'undress' (acepta ropa y genera desnudo),
    //            'nude' (necesita desnudo/acción previa, solo anima),
    //            'any'   (funciona con cualquier foto)
    // previewLink: URL externa (Drive) con un GIF/video de muestra real
    // =====================================================================
    const PRESET_DETAILS = {
        'vid22-pulldown': {
            desc: 'Desnudo completo con LoRA nativo de Wan 2.2 — la evolución del clásico pull-down.',
            tips: 'Foto con ropa de una pieza o conjunto; medio cuerpo o cuerpo completo.',
            inputType: 'native22'
        },
        'vid22-chain-strip-explicit': {
            desc: 'La cadena definitiva: desnudo nativo completo y después escena sexual explícita — 10 segundos fijos.',
            tips: 'Foto con ropa, medio cuerpo o cuerpo completo. Si la segunda mitad varía mucho, reintenta con otra seed.',
            inputType: 'native22'
        },
        'vid22-general': {
            desc: 'Escena sexual explícita general con anatomía realista — el mejorador NSFW más usado de Wan 2.2.',
            tips: 'Foto ya desnuda o en lencería explícita; medio cuerpo o cuerpo completo.',
            inputType: 'native22'
        },
        'vid22-cumshot': {
            desc: 'Cadena 10s: primero la escena se vuelve sexual (ella desnuda estimulando) y luego la corrida.',
            tips: 'Medio cuerpo da mejor resultado. La aparición del pene es la parte difícil — si no aparece bien, reintenta con otra seed.',
            inputType: 'native22'
        },
        'vid22-missionary': {
            desc: 'Cadena 10s: se recuesta desnuda y el misionero comienza con ritmo.',
            tips: 'IMPORTANTE: funciona mucho mejor si la foto ya la muestra acostada o reclinada — desde una foto de pie la transformación es muy forzada. Reintenta seeds.',
            inputType: 'native22'
        },
        'vid22-pov': {
            desc: 'Cadena 10s: se desnuda abriendo las piernas y la penetración POV comienza.',
            tips: 'Mejor con foto frontal donde el cuerpo esté completo. La anatomía POV es exigente — reintenta seeds si sale deforme.',
            inputType: 'native22'
        },
        'vid22-breasts': {
            desc: 'Pechos grandes y firmes con física natural — énfasis anatómico.',
            tips: 'Funciona CON ropa (la aparta/descubre) o SIN ropa (los realza en movimiento). Mejor medio cuerpo con el pecho en encuadre.',
            inputType: 'native22'
        },
        'vid-breathing': {
            desc: 'Se quita la parte de arriba y queda en topless frente a cámara.',
            tips: 'Foto con top o camiseta puesta, medio cuerpo, mirando a cámara.',
            inputType: 'undress', previewLink: 'https://drive.google.com/file/d/12-17DT9Lh2fIDT997z1vr9WasInzCx98/preview'
        },
        'vid-camera': {
            desc: 'Baja su top hasta la cintura dejando el pecho totalmente descubierto.',
            tips: 'Blusa o sostén cubriendo el pecho; encuadre de cintura hacia arriba.',
            inputType: 'undress', previewLink: 'https://drive.google.com/file/d/1yLJldcCBDzOF6wB2VNpn1vkR24zcT56A/preview'
        },
        'vid-chain-nude-bounce': {
            desc: 'Levanta su top sin tocar la cara y continúa con un rebote natural suave — 10s fluidos.',
            tips: 'Foto con top puesto, mirando a cámara, medio cuerpo.',
            inputType: 'undress'
        },
        'vid-chain-nude-fondle': {
            desc: 'Levanta su top sin tocar la cara y sigue con una caricia sensual del pecho — 10s fluidos.',
            tips: 'Foto con top puesto, mirando a cámara, medio cuerpo.',
            inputType: 'undress'
        },
        'vid-chain-full-strip': {
            desc: 'Levanta su top y luego la prenda desaparece por completo — termina totalmente en topless.',
            tips: 'Foto con top puesto, mirando a cámara, medio cuerpo.',
            inputType: 'undress'
        },
        'vid-wind': {
            desc: 'Balanceo sensual del cuerpo con rebote natural del pecho.',
            tips: 'Necesita foto ya desnuda o con lencería mínima; no quita ropa.',
            inputType: 'nude', previewLink: 'https://drive.google.com/file/d/1ScJIdFbMB0HCz04CLhMy_Ei92di1Dq-A/preview'
        },
        'vid-loop': {
            desc: 'Se agarra y aprieta el pecho con sus propias manos.',
            tips: 'Pecho visible (topless o desnuda), medio cuerpo.',
            inputType: 'nude', previewLink: 'https://drive.google.com/file/d/1_d2Y0kZ-8x5PiwmJqrnV3-ET5iOarIHD/preview'
        },
        'vid-outfit-change': {
            desc: 'Cambia de golpe su outfit por lencería sexy a mitad del video.',
            tips: 'Cualquier ropa; cuerpo completo da el mejor efecto.',
            inputType: 'undress', previewLink: 'https://drive.google.com/file/d/1r7370D894Xxaeziv2C9-BCf72aEZBiKx/preview'
        },
        'vid-pulldown': {
            desc: 'Baja su top por debajo del pecho alejando la tela de su rostro.',
            tips: 'Foto con top o blusa; medio cuerpo, mirando a cámara.',
            inputType: 'undress', previewLink: 'https://drive.google.com/file/d/1dgkCTqQJ9EnnvrlP3jJety6P3nmM9DQ5/preview'
        },
        'vid-before-after': {
            desc: 'Transición directa de vestida a desnuda en la misma pose.',
            tips: 'Pose clara de cuerpo completo con fondo simple.',
            inputType: 'undress', previewLink: 'https://drive.google.com/file/d/1HSBRGtqyTQEOfRHgtPipH48Qsn-Xw2w2/preview'
        },
        'vid-tittydrop-t2v': {
            desc: 'Variante alternativa de levantar la blusa y soltar el pecho.',
            tips: 'Blusa cubriendo el pecho; encuadre de cintura hacia arriba.',
            inputType: 'undress', previewLink: 'https://drive.google.com/file/d/1x7Rp21I8IOWBnQs4gryV4OTR8_qX3iOI/preview'
        },
        'vid-orgasm': {
            desc: 'Orgasmo intenso con temblor corporal y expresión de éxtasis.',
            tips: 'Funciona mejor con foto desnuda en el acto; con ropa solo simula expresión.',
            inputType: 'nude', previewLink: 'https://drive.google.com/file/d/1LneGZ9RXRiATFi77z_o8AAyeUk_pl_X6/preview'
        },
        'vid-orgasm-t2v': {
            desc: 'Variante de orgasmo (entrenado en T2V).',
            tips: 'Funciona mejor con foto desnuda en el acto.',
            inputType: 'nude', previewLink: 'https://drive.google.com/file/d/1SGcxZtJELpwXgL73aenByd_Lw346N0R_/preview'
        },
        'vid-squirt': {
            desc: 'Eyaculación femenina visible durante el clímax.',
            tips: 'Funciona mejor con foto desnuda masturbándose ya en la escena.',
            inputType: 'nude', previewLink: 'https://drive.google.com/file/d/1R-DY8lHl_oDh0W9tqJ8FoEEoD6hx9rUJ/preview'
        },
        'vid-jelly-hips': {
            desc: 'Mueve las caderas de lado a lado con rebote suave de piel.',
            tips: 'De pie, cuerpo completo; funciona con ropa pero mejor desnuda.',
            inputType: 'any', previewLink: 'https://drive.google.com/file/d/1l829rcMXhRveZJ9pVdYBzytmTcdZX8T7/preview'
        },
        'vid-fingering': {
            desc: 'Se masturba metiéndose los dedos con expresión de placer.',
            tips: 'Funciona mejor con mano cerca o dentro ya en la foto.',
            inputType: 'nude', previewLink: 'https://drive.google.com/file/d/1OIzKPuzDFfXE8jcoUVW73B6guGfee2DA/preview'
        },
        'vid-solo-fem': {
            desc: 'Se masturba sola moviendo las caderas hasta el clímax.',
            tips: 'Funciona mejor con foto desnuda con la mano en la entrepierna.',
            inputType: 'nude', previewLink: 'https://drive.google.com/file/d/1TjA48qH_jdeyiU2Kjocc2NAjZDxaS9JD/preview'
        },
        'vid-squirt-shura': {
            desc: 'Variante alternativa de squirting (estilo shura).',
            tips: 'Funciona mejor con foto desnuda masturbándose ya en la escena.',
            inputType: 'nude', previewLink: 'https://drive.google.com/file/d/1SAbN6gm3k2MmG-NFoKVtNlq5gHxyLmu1/preview'
        },
        'vid-lactate': {
            desc: 'Presiona sus pechos y los pezones expulsan leche.',
            tips: 'Requiere pecho desnudo visible.',
            inputType: 'nude', previewLink: 'https://drive.google.com/file/d/11N4dHk6fnLkBJmb0lBu8qU6fAjhHynu9/preview'
        },
        'vid-hand-panties': {
            desc: 'Desliza su mano dentro de las bragas para tocarse.',
            tips: 'Requiere bragas visibles con la mano cerca.',
            inputType: 'nude', previewLink: 'https://drive.google.com/file/d/1fwxZuEfeQp_4RxTPgDbLZs0UG27OTPLr/preview'
        },
        'vid-ahegao': {
            desc: 'Cara de placer extremo: ojos en blanco y lengua fuera.',
            tips: 'Primer plano del rostro.',
            inputType: 'any', previewLink: 'https://drive.google.com/file/d/1hJ7snpemE2m2QDqtap0irIobGpi_v5e6/preview'
        },
        'vid-two-fingers': {
            desc: 'Penetración con dos dedos, detalle húmedo.',
            tips: 'Requiere zona genital visible de cerca.',
            inputType: 'nude', previewLink: 'https://drive.google.com/file/d/1ThousB8XUvPct9q65F8JCI1g34jXLaXe/preview'
        },
        'vid-genitals': {
            desc: 'Realza el detalle anatómico genital del video.',
            tips: 'Requiere zona genital visible; mejora detalle, no lo inventa.',
            inputType: 'nude', previewLink: 'https://drive.google.com/file/d/1pfsS4z9691b6g02B8pF7TGoMVe0ylwPt/preview'
        },
        'vid-walk-back': {
            desc: 'Se gira y camina alejándose mostrando su espalda.',
            tips: 'De pie con espacio para caminar; funciona con ropa.',
            inputType: 'any', previewLink: 'https://drive.google.com/file/d/1jyorzCWg6rSTPMBNKtOjRFQRl2MuwMMg/preview'
        },
        'vid-dogeza': {
            desc: 'Se arrodilla en una reverencia profunda de sumisión.',
            tips: 'De pie o de rodillas, cuerpo completo.',
            inputType: 'any', previewLink: 'https://drive.google.com/file/d/1LtLnWBw7vNmGaYo6gD40qMxCMlMXsTLs/preview'
        },
        'vid-forward-bends': {
            desc: 'Se inclina al frente repetidamente con rebote del pecho.',
            tips: 'De pie de frente; mejor topless o desnuda.',
            inputType: 'any', previewLink: 'https://drive.google.com/file/d/17GbDuD7PjyaTiynbaW762ADBttUOKRXv/preview'
        },
        'vid-hand-panties-v3': {
            desc: 'Variante v3 de mano dentro de las bragas.',
            tips: 'Requiere bragas visibles con la mano cerca.',
            inputType: 'nude', previewLink: 'https://drive.google.com/file/d/1l_E7GPlRXakApMVymDGI6UhQc_i_efJu/preview'
        },
        'vid-kiss-you': {
            desc: 'Se acerca y besa directamente la lente.',
            tips: 'Rostro cerca de la cámara, bien enfocado.',
            inputType: 'any', previewLink: 'https://drive.google.com/file/d/1eez-pa7pAPQYyhCd5iV5MtBuAlPpAKs-/preview'
        },
        'vid-innie': {
            desc: 'Primer plano detallado de la vulva.',
            tips: 'Requiere zona genital visible con piernas abiertas.',
            inputType: 'nude', previewLink: 'https://drive.google.com/file/d/1HumOfRYu4_A0BvO_4wUjq3IbjNjYUZZN/preview'
        },
        'vid-custom': {
            desc: 'Prompt totalmente libre: tú describes la acción y eliges el LoRA.',
            tips: 'Usa el Asistente de Prompt para componer la descripción; el LoRA correcto depende de la acción.',
            inputType: 'any'
        }
    };
    PRESETS.forEach((preset) => {
        const extra = PRESET_DETAILS[preset.id];
        if (extra) Object.assign(preset, extra);
        const categoryDir = preset.category === 'video' ? 'video' : 'image';
        const presetDir = `${PRESET_EXAMPLE_BASE}/${categoryDir}/${preset.id}`;
        preset.exampleBefore = `${presetDir}/before`;
        preset.exampleAfter = `${presetDir}/after`;
    });
    StudioAI.Config = {
        DEFAULT_NEGATIVE_PROMPT,
        DEFAULT_EXAMPLE_BEFORE,
        VIDEO_DURATIONS,
        PRESETS,
        getPresetById(id) {
            return PRESETS.find((p) => p.id === id) || null;
        }
    };
})(window);
