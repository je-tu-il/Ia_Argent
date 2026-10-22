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

# Force UTF-8 encoding on Windows consoles
if hasattr(sys.stdout, "reconfigure"):
    sys.stdout.reconfigure(encoding="utf-8", errors="replace")
if hasattr(sys.stderr, "reconfigure"):
    sys.stderr.reconfigure(encoding="utf-8", errors="replace")

from config.settings import settings
from src.generator.prompt_engine import PromptEngine
from src.planner.content_calendar import ContentPlanner
from src.agent.dm_agent import DMAgent
from src.publisher.scheduler import PostScheduler


def print_banner():
    banner = """
======================================================================
  💰 IA_ARGENT — SUITE DE CRÉATION & MONÉTISATION D'AVATARS IA
======================================================================
  [1] Profils & Consistance Visuelle (SDXL, Flux, LoRA)
  [2] Calendrier Éditorial & Descriptions Virales
  [3] Agent Conversationnel & Tunnel de Vente (DM / Fanvue)
======================================================================
"""
    print(banner)


def cmd_characters():
    characters = PromptEngine.list_characters()
    print(f"\n🎭 Personnages enregistrés ({len(characters)}) :")
    for char_id in characters:
        engine = PromptEngine(char_id)
        prof = engine.profile
        print(f"  • [{char_id.upper()}] : {prof.get('name')} — {prof.get('archetype')}")
        print(f"    Style : {prof.get('facial_features', {}).get('hair')}, {prof.get('signature_outfit', {}).get('top', '')}")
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

        # Enregistrement optionnel dans la file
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

    # Message de bienvenue automatique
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
    print(f"Clé GEMINI_API_KEY   : {'Configurée' if settings.GEMINI_API_KEY else 'Non renseignée (mode fallback)'}")
    print(f"Modèle Gemini        : {settings.GEMINI_MODEL}")
    print(f"URL ComfyUI          : {settings.COMFYUI_URL}")
    print(f"Token Replicate      : {'Configuré' if settings.REPLICATE_API_TOKEN else 'Non renseigné'}")
    print(f"URL Funnel (Fanvue)  : {settings.FUNNEL_DESTINATION_URL}")
    print(f"Mention légale active: {settings.DISCLAIMER_ENABLED}")
    print(f"Texte mention légale : {settings.DISCLAIMER_TEXT}")
    print("-" * 50)
    if not (settings.BASE_DIR / ".env").exists():
        print("💡 Astuce : Copiez .env.example vers .env pour personnaliser vos clés.")
    else:
        print("✅ Fichier .env détecté.")


def interactive_menu():
    print_banner()
    while True:
        print("\nMenu Principal :")
        print("  1. Lister les personnages (REVO, Luna...)")
        print("  2. Générer un prompt d'image optimisé")
        print("  3. Planifier un calendrier éditorial (7 jours)")
        print("  4. Tester le Chat DM / Funnel de conversion")
        print("  5. Vérifier la configuration & l'environnement")
        print("  0. Quitter")

        choice = input("\nVotre choix [0-5] : ").strip()

        if choice == "1":
            cmd_characters()
        elif choice == "2":
            chars = PromptEngine.list_characters()
            print(f"Personnages disponibles : {', '.join(chars)}")
            c = input(f"Choisir un personnage [{chars[0] if chars else 'revo'}] : ").strip() or (chars[0] if chars else "revo")
            engine = PromptEngine(c)
            scenarios = list(engine.get_scenarios().keys())
            print(f"Scénarios disponibles : {', '.join(scenarios)}")
            s = input(f"Choisir un scénario (optionnel) [{scenarios[0] if scenarios else ''}] : ").strip() or (scenarios[0] if scenarios else None)
            cmd_prompt(c, s)
        elif choice == "3":
            chars = PromptEngine.list_characters()
            c = input(f"Choisir un personnage [{chars[0] if chars else 'revo'}] : ").strip() or (chars[0] if chars else "revo")
            cmd_plan(c)
        elif choice == "4":
            chars = PromptEngine.list_characters()
            c = input(f"Choisir un personnage [{chars[0] if chars else 'luna'}] : ").strip() or (chars[0] if chars else "luna")
            cmd_chat(c)
        elif choice == "5":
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
    
    prompt_parser = subparsers.add_parser("prompt", help="Générer un prompt")
    prompt_parser.add_argument("-c", "--character", default="revo", help="Identifiant du personnage")
    prompt_parser.add_argument("-s", "--scenario", default=None, help="Clé du scénario")
    prompt_parser.add_argument("-r", "--ratio", default="portrait_4_5", help="Ratio (portrait_4_5, story_9_16, square_1_1)")

    plan_parser = subparsers.add_parser("plan", help="Générer un planning éditorial")
    plan_parser.add_argument("-c", "--character", default="revo", help="Identifiant du personnage")
    plan_parser.add_argument("-d", "--days", type=int, default=7, help="Nombre de jours")

    chat_parser = subparsers.add_parser("chat", help="Lancer le simulateur de DM")
    chat_parser.add_argument("-c", "--character", default="luna", help="Identifiant du personnage")

    subparsers.add_parser("check-env", help="Vérifier la configuration")

    args = parser.parse_args()

    if not args.command:
        interactive_menu()
    elif args.command == "characters":
        cmd_characters()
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
