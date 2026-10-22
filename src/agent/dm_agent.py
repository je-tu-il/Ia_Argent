"""
Agent de messagerie privée (DM Automation & Funnel).
Simule et gère les conversations avec les abonnés selon la personnalité de l'avatar.
Oriente progressivement la discussion vers le lien d'abonnement exclusif (Fanvue/OnlyFans).
"""

import json
from pathlib import Path
from typing import List, Dict, Any, Optional
from config.settings import settings


class DMAgent:
    def __init__(self, character_id: str, user_id: str = "default_user"):
        self.character_id = character_id
        self.user_id = user_id
        self.char_dir = settings.CHARACTERS_DIR / character_id
        with open(self.char_dir / "profile.json", "r", encoding="utf-8") as f:
            self.profile = json.load(f)

        self.history_file = settings.CHATS_DIR / f"{character_id}_{user_id}.json"
        self.history = self._load_history()

    def _load_history(self) -> List[Dict[str, str]]:
        if self.history_file.exists():
            try:
                with open(self.history_file, "r", encoding="utf-8") as f:
                    return json.load(f)
            except Exception:
                return []
        return []

    def _save_history(self):
        settings.CHATS_DIR.mkdir(parents=True, exist_ok=True)
        with open(self.history_file, "w", encoding="utf-8") as f:
            json.dump(self.history, f, indent=2, ensure_ascii=False)

    def _build_system_prompt(self) -> str:
        name = self.profile.get("name", self.character_id)
        voice = self.profile.get("persona_voice", {})
        tone = voice.get("tone", "Naturel et chaleureux")
        funnel_url = settings.FUNNEL_DESTINATION_URL

        return f"""
        Tu es {name}. Tu discutes en direct sur les messages privés (DMs) Instagram avec un abonné.
        Ton profil : {self.profile.get("archetype", "Créateur de contenu")}.
        Ton style de communication : {tone}.
        
        DIRECTIVES STRICTES :
        1. Ne brise JAMAIS le personnage. Tu es {name}, une vraie personne dans la conversation.
        2. Sois toujours chaleureux, valorisant, engageant et un peu taquin.
        3. Fais des phrases courtes et naturelles comme un véritable message privé sur smartphone (pas de pavés formels).
        4. Au fur et à mesure de l'échange (dès le 2e ou 3e message), propose doucement de continuer la discussion ou de voir des photos/vidéos exclusives sur ton espace privé : {funnel_url}
        5. Respecte les règles d'éthique et reste courtois en toutes circonstances.
        """

    def reply(self, user_message: str) -> str:
        """Traite le message de l'utilisateur et renvoie la réponse de l'avatar."""
        self.history.append({"role": "user", "content": user_message})

        # Appel LLM (Gemini) si configuré
        if settings.GEMINI_API_KEY:
            reply_text = self._reply_gemini(user_message)
        else:
            reply_text = self._reply_scripted(user_message)

        self.history.append({"role": "assistant", "content": reply_text})
        self._save_history()
        return reply_text

    def _reply_gemini(self, user_message: str) -> str:
        try:
            from google import genai
            client = genai.Client(api_key=settings.GEMINI_API_KEY)
            
            system_instruction = self._build_system_prompt()
            # Construction du fil de conversation
            prompt_context = f"{system_instruction}\n\nHistorique récent :\n"
            for msg in self.history[-6:]:
                prompt_context += f"- {msg['role']}: {msg['content']}\n"
            prompt_context += f"\nRéponds au message : '{user_message}'"

            response = client.models.generate_content(
                model=settings.GEMINI_MODEL,
                contents=prompt_context,
            )
            return response.text.strip()
        except Exception as e:
            print(f"[Warning] LLM indisponible ({e}), passage en mode scripted.")
            return self._reply_scripted(user_message)

    def _reply_scripted(self, user_message: str) -> str:
        """Générateur de réponse contextuel sans dépendance externe."""
        name = self.profile.get("name", "Moi")
        exchange_count = len([m for m in self.history if m["role"] == "user"])
        link = settings.FUNNEL_DESTINATION_URL

        lower = user_message.lower()

        if exchange_count == 1:
            if self.character_id == "revo":
                return "Yo ! Bienvenue dans le crew. Content de te voir par ici. Quoi de neuf de ton côté ?"
            return f"Coucou ! Merci pour ton message 🥰 Ça fait trop plaisir de faire ta connaissance, tu as passé une bonne journée ?"

        if any(w in lower for w in ["vraie", "fake", "ia", "robot", "real"]):
            return "Haha je suis bien réelle dans mon univers ! Je crée mon propre contenu au quotidien. Viens voir mes stories exclusives si tu veux en savoir plus ✨"

        if exchange_count in (2, 3):
            if self.character_id == "revo":
                return f"Streetwear et projets en cours ! Si tu veux voir les coulisses de mes shootings et des drops limités, check mon lien privé : {link}"
            return f"C'est adorable de parler avec toi ! Ici sur Insta je ne peux pas toujours tout voir avec les spams... Je suis beaucoup plus active et intime sur mon espace privé : {link} Viens me faire un coucou là-bas 🥰"

        # Relance
        if self.character_id == "revo":
            return f"Toujours au charbon. Hésite pas à passer sur mon lien en bio pour les prochains drops exclusifs ⚡"
        return f"Je prépare de nouveaux clichés pour ce soir ! Tu as déjà rejoint ma page privée ? C'est par ici : {link} ✨ Dis-moi dès que tu y es !"

    def reset_history(self):
        """Réinitialise la conversation."""
        self.history = []
        if self.history_file.exists():
            self.history_file.unlink()
