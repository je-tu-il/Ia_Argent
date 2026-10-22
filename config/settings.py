"""
Configuration centralisée du projet Ia_Argent.
Charge les variables d'environnement depuis le fichier .env si présent.
"""

import os
from pathlib import Path
from dataclasses import dataclass

BASE_DIR = Path(__file__).resolve().parent.parent

# Chargement simple de .env sans dépendance stricte
env_file = BASE_DIR / ".env"
if env_file.exists():
    with open(env_file, "r", encoding="utf-8") as f:
        for line in f:
            line = line.strip()
            if line and not line.startswith("#") and "=" in line:
                key, val = line.split("=", 1)
                os.environ.setdefault(key.strip(), val.strip().strip('"').strip("'"))


@dataclass
class Settings:
    # Répertoires
    BASE_DIR: Path = BASE_DIR
    CHARACTERS_DIR: Path = BASE_DIR / "characters"
    DATA_DIR: Path = BASE_DIR / "data"
    GENERATED_DIR: Path = BASE_DIR / "data" / "generated"
    CHATS_DIR: Path = BASE_DIR / "data" / "chats"
    DOCS_DIR: Path = BASE_DIR / "docs"

    # API Keys & URLs
    GEMINI_API_KEY: str = os.getenv("GEMINI_API_KEY", "")
    GEMINI_MODEL: str = os.getenv("GEMINI_MODEL", "gemini-2.5-flash")

    REPLICATE_API_TOKEN: str = os.getenv("REPLICATE_API_TOKEN", "")
    COMFYUI_URL: str = os.getenv("COMFYUI_URL", "http://127.0.0.1:8188")
    EROMIFY_API_KEY: str = os.getenv("EROMIFY_API_KEY", "")

    BUFFER_ACCESS_TOKEN: str = os.getenv("BUFFER_ACCESS_TOKEN", "")
    BUFFER_PROFILE_ID: str = os.getenv("BUFFER_PROFILE_ID", "")
    INSTAGRAM_ACCOUNT_ID: str = os.getenv("INSTAGRAM_ACCOUNT_ID", "")
    META_ACCESS_TOKEN: str = os.getenv("META_ACCESS_TOKEN", "")

    FUNNEL_DESTINATION_URL: str = os.getenv(
        "FUNNEL_DESTINATION_URL", "https://fanvue.com/your_model_page"
    )
    DISCLAIMER_ENABLED: bool = os.getenv("DISCLAIMER_ENABLED", "true").lower() in ("true", "1", "yes")
    DISCLAIMER_TEXT: str = os.getenv(
        "DISCLAIMER_TEXT", "Image générée par Intelligence Artificielle (Loi n° 2023-451)"
    )


settings = Settings()
