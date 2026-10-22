"""
Moteur de génération de prompts vidéo optimisés pour Google Veo & Gemini Pro.
Format vertical 9:16 (TikTok / Reels / Shorts) avec directives cinématographiques,
mouvements de caméra réalistes et maintien de la cohérence du personnage.
"""

import json
from pathlib import Path
from typing import Dict, Any, List, Optional
from config.settings import settings


class VideoPromptEngine:
    def __init__(self, character_id: str = "mon_avatar"):
        self.character_id = character_id
        self.char_dir = settings.CHARACTERS_DIR / character_id
        if not self.char_dir.exists():
            # Fallback sur le premier personnage disponible
            available = [d.name for d in settings.CHARACTERS_DIR.iterdir() if d.is_dir()]
            self.character_id = available[0] if available else "revo"
            self.char_dir = settings.CHARACTERS_DIR / self.character_id

        self.profile = self._load_json(self.char_dir / "profile.json")
        self.templates = self._load_json(self.char_dir / "prompt_templates.json")

    def _load_json(self, path: Path) -> Dict[str, Any]:
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    def generate_veo_prompt(
        self,
        scene_description: str,
        camera_motion: str = "handheld_selfie",
        lighting: str = "natural_daylight",
        action: Optional[str] = None,
        duration_seconds: int = 5,
    ) -> Dict[str, Any]:
        """
        Construit un prompt vidéo prêt à copier-coller dans Gemini Pro / Google Veo.
        """
        base_desc = self.templates.get("base_positive", "")
        # Nettoyage si le prompt photo commence par un préfixe classique
        prefix_clean = base_desc
        for pfx in ["photorealistic portrait of ", "raw 35mm photo of ", "smartphone selfie photo of "]:
            if prefix_clean.lower().startswith(pfx):
                prefix_clean = prefix_clean[len(pfx):]
                break

        camera_motions = {
            "handheld_selfie": "Handheld front-facing smartphone camera with subtle natural hand tremor, realistic eye-level perspective.",
            "smooth_tracking": "Smooth cinematic camera tracking shot moving backward slowly as the subject walks forward.",
            "static_portrait": "Static eye-level medium portrait shot, shallow depth of field, sharp subject focus with creamy blurred background bokeh.",
            "slow_pan": "Slow horizontal camera pan revealing the subject from side profile to front view.",
            "orbit": "Subtle slow 45-degree rotational orbit around the subject.",
        }

        lighting_presets = {
            "natural_daylight": "Bright diffused natural ambient daylight from side window, soft shadows.",
            "golden_hour": "Warm golden hour sunset lighting, golden rim light accentuating hair edges, warm cinematic lens flare.",
            "indoor_warm": "Cozy indoor warm lamp lighting, intimate ambient glow, soft highlights on skin.",
            "urban_neon": "Night urban cinematic street lighting with soft colorful neon reflections.",
        }

        cam_text = camera_motions.get(camera_motion, camera_motions["handheld_selfie"])
        light_text = lighting_presets.get(lighting, lighting_presets["natural_daylight"])
        action_text = f"Action: {action}." if action else ""

        full_prompt = (
            f"A photorealistic vertical 9:16 video of {prefix_clean}. "
            f"Scene: {scene_description}. {action_text} "
            f"Camera movement: {cam_text} "
            f"Lighting: {light_text} "
            f"Motion details: natural fluid human movements, subtle blinking, gentle breathing, soft wind swaying hair. "
            f"Style: Cinematic photorealism, high dynamic range, natural skin pores and realistic micro-textures, zero artificial plastic smoothing, 4k 24fps."
        )

        return {
            "character": self.profile.get("name", self.character_id),
            "format": "Vertical 9:16 (TikTok / Instagram Reels / YouTube Shorts)",
            "camera_motion": camera_motion,
            "lighting": lighting,
            "scene": scene_description,
            "full_prompt": full_prompt,
            "instructions": "Copiez ce prompt directement dans Gemini Pro / Veo pour générer la vidéo.",
        }

    def generate_slot_prompts(self, slot_theme: str) -> List[Dict[str, Any]]:
        """
        Génère un lot de 3 prompts vidéo variés pour un créneau de 4 heures.
        """
        presets = {
            "matin": [
                {
                    "scene": "sitting on a sunlit balcony holding a warm cup of coffee, looking at the sunrise",
                    "camera": "handheld_selfie",
                    "lighting": "natural_daylight",
                    "action": "gently blowing on the coffee steam, taking a small sip and smiling warmly at the camera",
                },
                {
                    "scene": "standing in front of a bathroom mirror doing morning skincare routine",
                    "camera": "static_portrait",
                    "lighting": "indoor_warm",
                    "action": "applying facial serum, looking in mirror then turning to make eye contact with camera and winking",
                },
                {
                    "scene": "walking down apartment hallway carrying a tote bag, ready to start the day",
                    "camera": "smooth_tracking",
                    "lighting": "natural_daylight",
                    "action": "adjusting jacket strap, checking wristwatch with a determined confident expression",
                },
            ],
            "midi": [
                {
                    "scene": "sitting at an aesthetic outdoor cafe terrace enjoying an iced matcha latte",
                    "camera": "handheld_selfie",
                    "lighting": "natural_daylight",
                    "action": "stirring iced beverage with a straw, laughing spontaneously at something off-camera",
                },
                {
                    "scene": "walking through a vibrant city park during sunny lunch break",
                    "camera": "smooth_tracking",
                    "lighting": "natural_daylight",
                    "action": "turning around to smile back at the viewer, gentle breeze moving her hair",
                },
                {
                    "scene": "browsing boutique clothes rack in a minimalist fashion concept store",
                    "camera": "slow_pan",
                    "lighting": "natural_daylight",
                    "action": "examining a fabric texture, holding up a stylish piece against herself and nodding with approval",
                },
            ],
            "aprem": [
                {
                    "scene": "at a modern sunlit fitness and pilates studio stretching on a yoga mat",
                    "camera": "static_portrait",
                    "lighting": "natural_daylight",
                    "action": "stretching arms overhead, taking a deep breath with a calm relaxed face",
                },
                {
                    "scene": "walking through modern urban architecture with glass buildings in background",
                    "camera": "smooth_tracking",
                    "lighting": "natural_daylight",
                    "action": "checking smartphone screen, looking up towards the skyline with an inspired smile",
                },
                {
                    "scene": "sitting by an open bookstore window reading an art design book",
                    "camera": "slow_pan",
                    "lighting": "indoor_warm",
                    "action": "turning a glossy book page, tucking a strand of hair behind ear",
                },
            ],
            "soir": [
                {
                    "scene": "standing on a rooftop lounge overlooking city skyline during golden hour sunset",
                    "camera": "orbit",
                    "lighting": "golden_hour",
                    "action": "admiring the golden sunset, slowly turning towards the camera with a breathtaking genuine smile",
                },
                {
                    "scene": "sitting at an intimate candlelit cocktail lounge or dinner table",
                    "camera": "handheld_selfie",
                    "lighting": "indoor_warm",
                    "action": "raising a sparkling glass to toast towards camera with a playful and charming expression",
                },
                {
                    "scene": "walking along illuminated city boulevard under soft street lamps at night",
                    "camera": "smooth_tracking",
                    "lighting": "urban_neon",
                    "action": "looking back over shoulder, jacket casually draped over shoulders, confident night vibe",
                },
            ],
        }

        theme_key = slot_theme.lower()
        if theme_key not in presets:
            theme_key = "matin"

        configs = presets[theme_key]
        results = []
        for i, cfg in enumerate(configs, 1):
            prompt_obj = self.generate_veo_prompt(
                scene_description=cfg["scene"],
                camera_motion=cfg["camera"],
                lighting=cfg["lighting"],
                action=cfg["action"],
            )
            prompt_obj["video_number"] = i
            prompt_obj["slot"] = slot_theme
            results.append(prompt_obj)

        return results
