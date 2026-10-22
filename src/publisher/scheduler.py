"""
Gestionnaire de file d'attente et publication de contenu (Buffer / Meta API / Simulé).
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from datetime import datetime
from config.settings import settings


class PostScheduler:
    def __init__(self):
        self.queue_file = settings.DATA_DIR / "schedule.json"
        self.queue = self._load_queue()

    def _load_queue(self) -> List[Dict[str, Any]]:
        if self.queue_file.exists():
            try:
                with open(self.queue_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save_queue(self):
        settings.DATA_DIR.mkdir(parents=True, exist_ok=True)
        with open(self.queue_file, "w", encoding="utf-8") as f:
            json.dump(self.queue, f, indent=2, ensure_ascii=False)

    def add_to_queue(
        self,
        character_id: str,
        caption: str,
        image_path: Optional[str] = None,
        scheduled_time: Optional[str] = None,
        platform: str = "instagram",
    ) -> Dict[str, Any]:
        """Ajoute un nouveau post planifié."""
        post_item = {
            "id": f"post_{len(self.queue) + 1}_{datetime.now().strftime('%Y%m%d%H%M%S')}",
            "character_id": character_id,
            "caption": caption,
            "image_path": image_path or "placeholder.png",
            "scheduled_time": scheduled_time or datetime.now().isoformat(),
            "platform": platform,
            "status": "pending",
            "created_at": datetime.now().isoformat(),
        }
        self.queue.append(post_item)
        self._save_queue()
        return post_item

    def list_pending(self) -> List[Dict[str, Any]]:
        return [p for p in self.queue if p.get("status") == "pending"]

    def export_csv(self, output_path: Optional[Path] = None) -> Path:
        """Exporte le calendrier pour importation dans Buffer / Hootsuite / Notion."""
        target = output_path or (settings.DATA_DIR / "exports" / "calendar_export.csv")
        target.parent.mkdir(parents=True, exist_ok=True)

        import csv

        fieldnames = ["id", "character_id", "platform", "scheduled_time", "caption", "status"]
        with open(target, "w", newline="", encoding="utf-8") as f:
            writer = csv.DictWriter(f, fieldnames=fieldnames, extrasaction="ignore")
            writer.writeheader()
            for post in self.queue:
                writer.writerow(post)

        return target
