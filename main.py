#!/usr/bin/env python3
"""
IA_ARGENT - Plateforme de pilotage et d'automatisation d'avatars IA.
Point d'entrée CLI et interactif.
"""

import sys
import os
import argparse
import json
from pathlib import Path
from datetime import datetime

# Force UTF-8 encoding on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from config.settings import settings
from src.generator.prompt_engine import PromptEngine
from src.generator.video_prompt_engine import VideoPromptEngine
from src.planner.content_calendar import ContentPlanner
from src.planner.video_slot_manager import VideoSlotManager
from src.agent.dm_agent import DMAgent
from src.publisher.scheduler import PostScheduler


def print_banner():
    banner = """
======================================================================
  💰 IA_ARGENT — SUITE DE CRÉATION & MONÉTISATION D'AVATARS IA
======================================================================
  [1] Profils & Cohérence Visuelle (SDXL, Flux, Veo, Gemini Pro)
  [2] Gestionnaire de Créneaux Vidéo (3 vidéos toutes les 4 heures)
  [3] Calendrier Éditorial & Descriptions Virales
  [4] Agent Conversationnel & Tunnel de Vente (DM / Fanvue)
======================================================================
"""
    print(banner)


def cmd_characters():
    characters = PromptEngine.list_characters()
    print(f"\n🎭 Personnages enregistrés ({len(characters)}) :")
    for char_id in characters:
        engine = PromptEngine(char_id)
        prof = engine.profile
        outfit = prof.get("signature_outfit", {})
        outfit_desc = outfit.get("top") or outfit.get("casual") or ""
        print(f"  • [{char_id.upper()}] : {prof.get('name')} — {prof.get('archetype')}")
        print(f"    Style : {prof.get('facial_features', {}).get('hair', 'N/A')}, {outfit_desc}")
    print()


def cmd_prompt(character: str, scenario: str = None, aspect_ratio: str = "portrait_4_5"):
    try:
        engine = PromptEngine(character)
    except FileNotFoundError:
        print(f"❌ Erreur: Personnage '{character}' non trouvé.")
        return

    data = engine.build_prompt(scenario_key=scenario, aspect_ratio=aspect_ratio)
    print(f"\n🎨 PROMPT GÉNÉRÉ POUR {data['character']} ({data['aspect_ratio']}):")
    print("-" * 70)
    print("PROMPT POSITIF :")
    print(data["positive_prompt"])
    print("\nPROMPT NÉGATIF :")
    print(data["negative_prompt"])
    print("\nPARAMÈTRES RECOMMANDÉS :")
    print(f"Dimensions : {data['dimensions']['width']}x{data['dimensions']['height']}")
    print(f"Steps : {data['recommended_steps']} | CFG : {data['cfg_scale']} | Sampler : {data['sampler']}")
    print("-" * 70)


def cmd_video_slots(character: str = "mon_avatar", slot_id: str = None, export_txt: bool = True):
    """Génère les 3 prompts vidéo prêts pour Gemini Pro / Google Veo (3 vidéos / 4h)."""
    slot_mgr = VideoSlotManager(character_id=character)
    current_slot = slot_mgr.get_current_slot()
    target_slot = (
        next((s for s in slot_mgr.SLOTS if s["id"] == slot_id), current_slot)
        if slot_id
        else current_slot
    )
    next_reset = slot_mgr.get_next_slot_time()
    time_left = next_reset - datetime.now()
    hours_left = int(time_left.total_seconds() // 3600)
    mins_left = int((time_left.total_seconds() % 3600) // 60)

    print("\n" + "=" * 70)
    print(f"🎬 CRÉNEAU VIDÉO EN COURS : {target_slot['name'].upper()}")
    print(f"👤 Modèle sélectionné : {character.upper()}")
    print(f"⏳ Prochain renouvellement de quota (4h) : {next_reset.strftime('%Hh%M')} (dans {hours_left}h{mins_left:02d})")
    print("🎯 Quota : 3 vidéos à copier-coller dans Gemini Pro / Google Veo")
    print("=" * 70)

    prompts = slot_mgr.generate_slot(slot_id=target_slot["id"])

    for p in prompts:
        print(f"\n📹 [VIDÉO #{p['video_number']}] — Format: {p['format']}")
        print(f"Mouvement caméra : {p['camera_motion']} | Éclairage : {p['lighting']}")
        print("Prompt à copier dans Gemini Pro :")
        print("-" * 70)
        print(p["full_prompt"])
        print("-" * 70)

    if export_txt:
        file_path = slot_mgr.export_slot_text(prompts, target_slot["name"])
        print(f"\n💾 Fichier exporté prêt pour copier-coller rapide :")
        print(f"   --> {file_path}")


def cmd_new_character():
    """Assistant interactif pour créer ou remplacer un modèle d'avatar."""
    print("\n" + "=" * 60)
    print("👤 ASSISTANT DE CONFIGURATION DE MODÈLE (AVATAR IA)")
    print("=" * 60)
    print("Remplissez les informations ci-dessous pour configurer votre propre avatar.\n")

    char_id = input("1. Identifiant unique (ex: mon_modele, emma, alex) : ").strip().lower().replace(" ", "_")
    if not char_id:
        char_id = "mon_avatar"

    target_dir = settings.CHARACTERS_DIR / char_id
    if target_dir.exists():
        confirm = input(f"Le personnage '{char_id}' existe déjà. L'écraser/remplacer ? (o/n) : ").strip().lower()
        if confirm not in ("o", "oui", "y", "yes"):
            print("Configuration annulée.")
            return

    name = input("2. Nom d'affichage de l'avatar (ex: Emma Laurent) : ").strip() or "Mon Avatar"
    archetype = input("3. Archétype / Niche (ex: Fitness & Lifestyle, Streetwear, Luxe) : ").strip() or "Lifestyle Creator"
    gender = input("4. Genre (female / male) [female] : ").strip().lower() or "female"
    age = input("5. Âge apparent (ex: 22 ans) : ").strip() or "23 ans"
    eyes = input("6. Couleur des yeux (ex: vert émeraude, marron chaud) : ").strip() or "Bleus"
    hair = input("7. Cheveux (couleur, longueur, style) (ex: châtain balayé, ondulé mi-long) : ").strip() or "Blond naturel, ondulé"
    outfit = input("8. Tenue signature / habituelle (ex: top en lin blanc, jean vintage) : ").strip() or "Top minimaliste et jean élégant"
    funnel_url = input("9. Lien de monétisation (Fanvue / Patreon / Instagram) [laisser vide si défaut] : ").strip() or settings.FUNNEL_DESTINATION_URL

    target_dir.mkdir(parents=True, exist_ok=True)

    # Création du profile.json
    profile_data = {
        "id": char_id,
        "name": name,
        "archetype": archetype,
        "demographics": {
            "gender": gender,
            "apparent_age": age,
            "origin": "Européenne",
            "height": "170 cm",
            "physique": "Athlétique / Élégant",
        },
        "facial_features": {
            "eyes": eyes,
            "hair": hair,
            "facial_hair": "Aucune" if gender == "female" else "Moustache fine",
            "expression": "Sourire naturel et chaleureux, regard direct caméra",
            "skin_texture": "Grain de peau réaliste, pores visibles, imperfections subtiles naturelles",
        },
        "signature_outfit": {
            "casual": outfit,
            "accessories": "Bijoux discrets et montre soignée",
        },
        "aesthetic_guidelines": [
            "Toujours conserver les mêmes traits du visage et la même coiffure",
            "Rendu caméra 35mm / smartphone spontané, sans retouche artificielle",
            "Lumière naturelle en journée, golden hour ou éclairage intérieur tamisé",
        ],
        "persona_voice": {
            "tone": "Naturelle, spontanée, complice et positive",
            "catchphrases": ["Prête pour la journée ✨", "Passez me voir en message privé 💬"],
            "target_audience": "Lifestyle, mode et exclusivités",
        },
        "funnel_config": {
            "subscription_platform": "Fanvue / Patreon",
            "monthly_price": 14.99,
            "destination_url": funnel_url,
        },
    }

    with open(target_dir / "profile.json", "w", encoding="utf-8") as f:
        json.dump(profile_data, f, indent=2, ensure_ascii=False)

    # Création du prompt_templates.json adapté
    pronoun = "woman" if gender == "female" else "man"
    base_pos = (
        f"photorealistic portrait of {name}, a {age} European {pronoun}, {eyes} eyes, {hair}, "
        f"natural skin texture with visible fine pores, soft imperfections, wearing {outfit}, "
        f"warm ambient daylight, candid aesthetic, shot on 35mm lens, 8k resolution"
    )

    templates_data = {
        "base_positive": base_pos,
        "negative_prompt": "cartoon, 3d render, illustration, doll-like, plastic skin, airbrush, extra fingers, mutated hands, blurry, bad anatomy, deformed eyes, exaggerated makeup, oversaturated",
        "video_base_directive": "A vertical 9:16 high-definition video of the same character. Natural fluid movement, subtle eye blinks, gentle head turns, breathing motion. Handheld smartphone camera motion with subtle micro-shakes. Photorealistic cinematic lighting, 24fps.",
        "scenarios": {
            "morning_coffee": "holding a warm ceramic mug of coffee near a sunlit window, cozy oversized knitwear, soft natural morning smile",
            "city_walk": "walking gracefully towards the camera along a picturesque city street, candid motion, camera tracking smoothly",
            "golden_hour": "sitting outdoors during golden hour sunset, warm rim lighting on hair, looking into camera and smiling",
            "night_aesthetic": "sitting at a modern cafe under warm ambient lights, natural evening glow, relaxed and intimate vibe",
        },
    }

    with open(target_dir / "prompt_templates.json", "w", encoding="utf-8") as f:
        json.dump(templates_data, f, indent=2, ensure_ascii=False)

    print(f"\n✅ Modèle '{name}' ({char_id}) créé avec succès dans characters/{char_id}/ !")
    print("Vous pouvez maintenant générer des prompts photos ou des créneaux vidéos pour ce modèle.")


def cmd_plan(character: str, days: int = 7):
    try:
        planner = ContentPlanner(character)
    except FileNotFoundError:
        print(f"❌ Erreur: Personnage '{character}' non trouvé.")
        return

    print(f"\n📅 CALENDRIER ÉDITORIAL ({days} JOURS) POUR {character.upper()} :")
    plan = planner.generate_weekly_plan(days=days)

    scheduler = PostScheduler()
    for item in plan:
        print("=" * 65)
        print(f"📌 {item['day']} | Format: {item['format']} | Thème: {item['theme']}")
        print(f"Scène recommandée : {item['scene_reference']}")
        print("-" * 65)
        print("LÉGENDE :")
        print(item["caption"])
        print("\nHASHTAGS :")
        print(" ".join(item["hashtags"]))
        print("=" * 65)

        scheduler.add_to_queue(
            character_id=character,
            caption=item["caption"],
            image_path=f"data/generated/{character}_{item['scene_reference']}.png",
        )

    print(f"\n✅ {len(plan)} publications ajoutées à la file d'attente (data/schedule.json) !")


def cmd_chat(character: str):
    try:
        agent = DMAgent(character, user_id="cli_tester")
    except FileNotFoundError:
        print(f"❌ Erreur: Personnage '{character}' non trouvé.")
        return

    name = agent.profile.get("name", character)
    print(f"\n💬 SESSION DM INTERACTIVE AVEC {name.upper()}")
    print("Tapez 'exit' pour quitter, 'reset' pour effacer l'historique.")
    print("-" * 60)

    welcome = agent.reply("Salut !")
    print(f"[{name}] : {welcome}")

    while True:
        try:
            user_input = input("\n[Vous] : ").strip()
            if not user_input:
                continue
            if user_input.lower() in ("exit", "quit"):
                print("Fin de la session.")
                break
            if user_input.lower() == "reset":
                agent.reset_history()
                print("Historique réinitialisé.")
                continue

            reply = agent.reply(user_input)
            print(f"[{name}] : {reply}")
        except (KeyboardInterrupt, EOFError):
            print("\nSortie.")
            break


def cmd_check_env():
    print("\n🔍 VÉRIFICATION DE L'ENVIRONNEMENT :")
    print("-" * 50)
    print(f"Dossier racine       : {settings.BASE_DIR}")
    print(f"Clé GEMINI_API_KEY   : {'Configurée' if settings.GEMINI_API_KEY else 'Non renseignée (mode manuel / fallback)'}")
    print(f"Modèle Gemini        : {settings.GEMINI_MODEL}")
    print(f"URL Funnel (Fanvue)  : {settings.FUNNEL_DESTINATION_URL}")
    print(f"Mention légale active: {settings.DISCLAIMER_ENABLED}")
    print(f"Texte mention légale : {settings.DISCLAIMER_TEXT}")
    print("-" * 50)
    if not (settings.BASE_DIR / ".env").exists():
        print("💡 Astuce : Copiez .env.example vers .env pour personnaliser vos réglages.")
    else:
        print("✅ Fichier .env détecté.")


def interactive_menu():
    print_banner()
    while True:
        print("\nMenu Principal :")
        print("  1. 🎭 Lister les avatars disponibles")
        print("  2. 🎬 Générer les 3 vidéos du créneau (Quota Gemini Pro 4h)")
        print("  3. 🎨 Générer un prompt photo pour un avatar")
        print("  4. 👤 Configurer ou remplacer un avatar (Assistant interactif)")
        print("  5. 📅 Planifier un calendrier éditorial (légendes & hashtags)")
        print("  6. 💬 Tester le simulateur de DM / Funnel de conversion")
        print("  7. 🔍 Vérifier la configuration & l'environnement")
        print("  0. 🚪 Quitter")

        choice = input("\nVotre choix [0-7] : ").strip()

        if choice == "1":
            cmd_characters()
        elif choice == "2":
            chars = PromptEngine.list_characters()
            c = input(f"Choisir un modèle [{chars[0] if chars else 'mon_avatar'}] : ").strip() or (chars[0] if chars else "mon_avatar")
            cmd_video_slots(character=c)
        elif choice == "3":
            chars = PromptEngine.list_characters()
            c = input(f"Choisir un modèle [{chars[0] if chars else 'mon_avatar'}] : ").strip() or (chars[0] if chars else "mon_avatar")
            engine = PromptEngine(c)
            scenarios = list(engine.get_scenarios().keys())
            print(f"Scénarios disponibles : {', '.join(scenarios)}")
            s = input(f"Choisir un scénario [{scenarios[0] if scenarios else ''}] : ").strip() or (scenarios[0] if scenarios else None)
            cmd_prompt(c, s)
        elif choice == "4":
            cmd_new_character()
        elif choice == "5":
            chars = PromptEngine.list_characters()
            c = input(f"Choisir un modèle [{chars[0] if chars else 'mon_avatar'}] : ").strip() or (chars[0] if chars else "mon_avatar")
            cmd_plan(c)
        elif choice == "6":
            chars = PromptEngine.list_characters()
            c = input(f"Choisir un modèle [{chars[0] if chars else 'mon_avatar'}] : ").strip() or (chars[0] if chars else "mon_avatar")
            cmd_chat(c)
        elif choice == "7":
            cmd_check_env()
        elif choice == "0":
            print("À bientôt !")
            break
        else:
            print("Choix invalide.")


def main():
    parser = argparse.ArgumentParser(description="Ia_Argent AI Influencer Platform")
    subparsers = parser.add_subparsers(dest="command")

    subparsers.add_parser("characters", help="Lister les personnages")

    video_parser = subparsers.add_parser("video-slot", help="Générer les 3 vidéos du créneau de 4h (Gemini Pro / Veo)")
    video_parser.add_argument("-c", "--character", default="mon_avatar", help="Identifiant du modèle")
    video_parser.add_argument("-s", "--slot", default=None, help="ID du créneau (slot_1 à slot_6)")

    subparsers.add_parser("new-character", help="Assistant de création/modification d'avatar")

    prompt_parser = subparsers.add_parser("prompt", help="Générer un prompt photo")
    prompt_parser.add_argument("-c", "--character", default="mon_avatar", help="Identifiant du modèle")
    prompt_parser.add_argument("-s", "--scenario", default=None, help="Clé du scénario")
    prompt_parser.add_argument("-r", "--ratio", default="portrait_4_5", help="Ratio (portrait_4_5, story_9_16, square_1_1)")

    plan_parser = subparsers.add_parser("plan", help="Générer un planning éditorial")
    plan_parser.add_argument("-c", "--character", default="mon_avatar", help="Identifiant du modèle")
    plan_parser.add_argument("-d", "--days", type=int, default=7, help="Nombre de jours")

    chat_parser = subparsers.add_parser("chat", help="Lancer le simulateur de DM")
    chat_parser.add_argument("-c", "--character", default="mon_avatar", help="Identifiant du modèle")

    subparsers.add_parser("check-env", help="Vérifier la configuration")

    args = parser.parse_args()

    if not args.command:
        interactive_menu()
    elif args.command == "characters":
        cmd_characters()
    elif args.command == "video-slot":
        cmd_video_slots(character=args.character, slot_id=args.slot)
    elif args.command == "new-character":
        cmd_new_character()
    elif args.command == "prompt":
        cmd_prompt(args.character, args.scenario, args.ratio)
    elif args.command == "plan":
        cmd_plan(args.character, args.days)
    elif args.command == "chat":
        cmd_chat(args.character)
    elif args.command == "check-env":
        cmd_check_env()


if __name__ == "__main__":
    main()
