"""
Moteur de génération de prompts pour modèles de diffusion (SDXL, Flux, Midjourney).
Gère la cohérence visuelle, les déclinaisons de scènes et l'intégration des LoRA.
"""

import json
from pathlib import Path
from typing import Dict, Any, Optional
from config.settings import settings


class PromptEngine:
    def __init__(self, character_id: str):
        self.character_id = character_id
        self.char_dir = settings.CHARACTERS_DIR / character_id
        self.profile = self._load_json(self.char_dir / "profile.json")
        self.templates = self._load_json(self.char_dir / "prompt_templates.json")

    def _load_json(self, path: Path) -> Dict[str, Any]:
        if not path.exists():
            raise FileNotFoundError(f"Fichier introuvable : {path}")
        with open(path, "r", encoding="utf-8") as f:
            return json.load(f)

    @classmethod
    def list_characters(cls) -> list[str]:
        """Retourne la liste des personnages disponibles."""
        if not settings.CHARACTERS_DIR.exists():
            return []
        return [
            d.name
            for d in settings.CHARACTERS_DIR.iterdir()
            if d.is_dir() and (d / "profile.json").exists()
        ]

    def get_scenarios(self) -> Dict[str, str]:
        """Retourne la liste des scènes prédéfinies."""
        return self.templates.get("scenarios", {})

    def build_prompt(
        self,
        scenario_key: Optional[str] = None,
        custom_scene: Optional[str] = None,
        aspect_ratio: str = "portrait_4_5",
        lighting: Optional[str] = None,
        outfit_override: Optional[str] = None,
    ) -> Dict[str, Any]:
        """
        Construit le prompt complet positif, négatif et les paramètres de ratio.
        """
        base_positive = self.templates.get("base_positive", "")
        negative_prompt = self.templates.get("negative_prompt", "")

        # Choix de la scène
        scenarios = self.templates.get("scenarios", {})
        if custom_scene:
            scene_desc = custom_scene
        elif scenario_key and scenario_key in scenarios:
            scene_desc = scenarios[scenario_key]
        else:
            scene_desc = "posing naturally, engaging with the camera"

        # Variations d'éclairage
        light_desc = f", {lighting}" if lighting else ""
        outfit_desc = f", wearing {outfit_override}" if outfit_override else ""

        full_positive = f"{base_positive}. Scene: {scene_desc}{outfit_desc}{light_desc}."

        # Ratios standards réseaux sociaux
        ratios = {
            "portrait_4_5": {"width": 896, "height": 1152, "ratio": "4:5 (Instagram Feed)"},
            "story_9_16": {"width": 832, "height": 1216, "ratio": "9:16 (TikTok / Reels)"},
            "square_1_1": {"width": 1024, "height": 1024, "ratio": "1:1 (Post Carré)"},
            "landscape_16_9": {"width": 1216, "height": 832, "ratio": "16:9 (Landscape / Banner)"},
        }

        ratio_info = ratios.get(aspect_ratio, ratios["portrait_4_5"])

        return {
            "character": self.profile.get("name", self.character_id),
            "positive_prompt": full_positive,
            "negative_prompt": negative_prompt,
            "aspect_ratio": ratio_info["ratio"],
            "dimensions": {"width": ratio_info["width"], "height": ratio_info["height"]},
            "recommended_steps": 30,
            "cfg_scale": 7.0,
            "sampler": "DPM++ 2M Karras",
        }

    def export_comfyui_payload(self, prompt_data: Dict[str, Any]) -> Dict[str, Any]:
        """
        Exporte un payload standard pour l'API ComfyUI / SDXL / Flux.
        """
        return {
            "prompt": {
                "3": {
                    "class_type": "KSampler",
                    "inputs": {
                        "cfg": prompt_data["cfg_scale"],
                        "steps": prompt_data["recommended_steps"],
                        "sampler_name": "dpmpp_2m",
                        "scheduler": "karras",
                        "denoise": 1.0,
                    },
                },
                "6": {
                    "class_type": "CLIPTextEncode",
                    "inputs": {"text": prompt_data["positive_prompt"]},
                },
                "7": {
                    "class_type": "CLIPTextEncode",
                    "inputs": {"text": prompt_data["negative_prompt"]},
                },
                "5": {
                    "class_type": "EmptyLatentImage",
                    "inputs": {
                        "width": prompt_data["dimensions"]["width"],
                        "height": prompt_data["dimensions"]["height"],
                        "batch_size": 1,
                    },
                },
            }
        }
