"""
Gestionnaire de créneaux de génération vidéo (Quota Gemini Pro : 3 vidéos toutes les 4h).
Permet de planifier, exporter et cocher les lots de 3 vidéos par créneau de 4 heures.
"""

import json
from pathlib import Path
from datetime import datetime, timedelta
from typing import Dict, Any, List, Optional
from config.settings import settings
from src.generator.video_prompt_engine import VideoPromptEngine


class VideoSlotManager:
    SLOTS = [
        {"id": "slot_1", "name": "Matinée (08h - 12h)", "theme": "matin", "start_hour": 8},
        {"id": "slot_2", "name": "Déjeuner (12h - 16h)", "theme": "midi", "start_hour": 12},
        {"id": "slot_3", "name": "Après-midi (16h - 20h)", "theme": "aprem", "start_hour": 16},
        {"id": "slot_4", "name": "Soirée (20h - 00h)", "theme": "soir", "start_hour": 20},
        {"id": "slot_5", "name": "Nuit (00h - 04h)", "theme": "soir", "start_hour": 0},
        {"id": "slot_6", "name": "Aube (04h - 08h)", "theme": "matin", "start_hour": 4},
    ]

    def __init__(self, character_id: str = "mon_avatar"):
        self.character_id = character_id
        self.state_file = settings.DATA_DIR / "video_slots_state.json"
        self.state = self._load_state()

    def _load_state(self) -> Dict[str, Any]:
        if self.state_file.exists():
            try:
                with open(self.state_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                pass
        return {"current_day": datetime.now().strftime("%Y-%m-%d"), "slots": {}}

    def _save_state(self):
        settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
        with open(self.state_file, "w", encoding="utf-8") as f:
            json.dump(self.state, f, indent=2, ensure_ascii=False)

    def get_current_slot(self) -> Dict[str, Any]:
        """Détermine quel est le créneau actif selon l'heure locale."""
        current_hour = datetime.now().hour
        for slot in sorted(self.SLOTS, key=lambda s: s["start_hour"], reverse=True):
            if current_hour >= slot["start_hour"]:
                return slot
        return self.SLOTS[-1]

    def get_next_slot_time(self) -> datetime:
        """Calcule l'heure exacte du prochain créneau de 4h."""
        now = datetime.now()
        current_hour = now.hour
        next_hour = ((current_hour // 4) + 1) * 4
        if next_hour >= 24:
            next_time = (now + timedelta(days=1)).replace(hour=next_hour % 24, minute=0, second=0, microsecond=0)
        else:
            next_time = now.replace(hour=next_hour, minute=0, second=0, microsecond=0)
        return next_time

    def generate_slot(self, slot_id: Optional[str] = None) -> List[Dict[str, Any]]:
        """Génère les 3 prompts vidéo prêts pour un créneau."""
        if slot_id:
            slot = next((s for s in self.SLOTS if s["id"] == slot_id), self.get_current_slot())
        else:
            slot = self.get_current_slot()

        engine = VideoPromptEngine(self.character_id)
        prompts = engine.generate_slot_prompts(slot["theme"])

        # Enregistrement dans l'état
        slot_key = f"{datetime.now().strftime('%Y-%m-%d')}_{slot['id']}"
        self.state["slots"][slot_key] = {
            "slot_id": slot["id"],
            "slot_name": slot["name"],
            "character_id": self.character_id,
            "generated_at": datetime.now().isoformat(),
            "videos": [
                {"number": p["video_number"], "prompt": p["full_prompt"], "done": False}
                for p in prompts
            ],
        }
        self._save_state()
        return prompts

    def export_slot_text(self, prompts: List[Dict[str, Any]], slot_name: str) -> Path:
        """
        Exporte les 3 prompts dans un fichier texte ultra-simple à copier-coller.
        """
        export_dir = settings.DATA_DIR / "exports"
        export_dir.mkdir(parents=True, exist_ok=True)
        file_path = export_dir / f"slot_{datetime.now().strftime('%Y%m%d_%H%M')}.txt"

        lines = [
            f"=== CRENEAU : {slot_name} ===",
            f"Modele : {self.character_id}",
            f"Quota : 3 videos / 4h (Gemini Pro / Google Veo)",
            "=" * 60,
            "",
        ]

        for p in prompts:
            lines.append(f"--- VIDEO #{p['video_number']} ---")
            lines.append(f"Format : {p['format']}")
            lines.append("PROMPT A COPIER DANS GEMINI PRO :")
            lines.append(p["full_prompt"])
            lines.append("")
            lines.append("-" * 60)
            lines.append("")

        with open(file_path, "w", encoding="utf-8") as f:
            f.write("\n".join(lines))

        return file_path
