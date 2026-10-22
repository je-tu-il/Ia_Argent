"""
Générateur de calendrier éditorial et de légendes optimisées pour les réseaux sociaux.
Utilise l'API Gemini ou un moteur de templates dynamique avec intégration légale.
"""

import json
from typing import List, Dict, Any, Optional
from config.settings import settings


class ContentPlanner:
    def __init__(self, character_id: str):
        self.character_id = character_id
        self.char_dir = settings.CHARACTERS_DIR / character_id
        with open(self.char_dir / "profile.json", "r", encoding="utf-8") as f:
            self.profile = json.load(f)

    def _call_gemini_api(self, prompt: str) -> Optional[str]:
        """Appelle l'API Gemini si la clé est présente."""
        if not settings.GEMINI_API_KEY:
            return None

        try:
            from google import genai
            client = genai.Client(api_key=settings.GEMINI_API_KEY)
            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt,
            )
            return response.text
        except Exception as e:
            print(f"[Warning] Échec appel Gemini API: {e}. Bascule sur le générateur local.")
            return None

    def generate_weekly_plan(self, days: int = 7) -> List[Dict[str, Any]]:
        """
        Génère un planning de publication sur N jours.
        """
        character_name = self.profile.get("name", self.character_id)
        voice = self.profile.get("persona_voice", {})
        archetype = self.profile.get("archetype", "Influencer")

        themes_pool = [
            ("Lundi", "Motivation & Routine du matin", "Reels", "morning_coffee"),
            ("Mardi", "Behind the scenes / Lifestyle urbain", "Carousel", "street_candid"),
            ("Mercredi", "Workout / Fitness / Énergie", "Reels", "gym_workout"),
            ("Jeudi", "Q&A en Stories + Post intimiste", "Single Photo", "cozy_evening"),
            ("Vendredi", "Outfit of the day (OOTD)", "Carousel", "golden_hour_rooftop"),
            ("Samedi", "Sortie week-end / Teaser contenu exclusif", "Reels", "night_drive"),
            ("Dimanche", "Relaxation & Message intime pour la communauté", "Single Photo", "golden_hour_beach"),
        ]

        plan = []
        for i in range(min(days, len(themes_pool))):
            day_name, theme, format_type, scene_ref = themes_pool[i]

            disclaimer = f"\n\n---\n⚖️ {settings.DISCLAIMER_TEXT}" if settings.DISCLAIMER_ENABLED else ""

            # Génération légende
            caption = self._generate_caption(theme, format_type) + disclaimer

            plan.append({
                "day": day_name,
                "character": character_name,
                "archetype": archetype,
                "theme": theme,
                "format": format_type,
                "scene_reference": scene_ref,
                "caption": caption,
                "hashtags": self._get_hashtags(),
                "cta": "Lien en bio pour accéder au contenu exclusif & me parler en direct ✨",
            })

        return plan

    def _generate_caption(self, theme: str, format_type: str) -> str:
        """Génère la légende selon le ton du personnage."""
        voice = self.profile.get("persona_voice", {})
        tone = voice.get("tone", "Naturel et engageant")
        name = self.profile.get("name", "Creator")

        gemini_prompt = f"""
        Tu es {name}, un avatar d'influenceur ({tone}).
        Rédige une légende Instagram captivante pour le thème suivant : "{theme}".
        Format du post : {format_type}.
        Règles :
        - Reste authentique, engageant et concis (3 à 5 lignes max).
        - Inclus une question ouverte pour inciter les commentaires.
        - Ajoute des emojis adaptés.
        """

        ai_caption = self._call_gemini_api(gemini_prompt)
        if ai_caption:
            return ai_caption.strip()

        # Fallback local
        if self.character_id == "revo":
            return (
                f"La discipline bat le talent à chaque round. Focus sur la vision, pas sur le bruit.\n\n"
                f"Qu'est-ce qui vous motive le plus cette semaine ? Balancez en commentaire ⚡"
            )
        else:
            return (
                f"Un petit moment de calme avant que la journée ne commence vraiment ☕✨\n\n"
                f"Vous êtes plutôt team matin ou team nuit ? Dites-moi en commentaire, je réponds à tout le monde 🥰"
            )

    def _get_hashtags(self) -> List[str]:
        if self.character_id == "revo":
            return [
                "#StreetwearStyle",
                "#UrbanAesthetic",
                "#MenStyle",
                "#CandidPhotography",
                "#OakleyJuliet",
                "#CyberPunkVibes",
                "#VirtualModel",
                "#AIInfluencer",
            ]
        return [
            "#LifestyleVibes",
            "#GoldenHour",
            "#MorningRoutine",
            "#AestheticFeed",
            "#CandidMoments",
            "#VirtualInfluencer",
            "#AIModel",
            "#DailyVibes",
        ]
