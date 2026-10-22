# 🛠️ Guide d'Installation & Prise en Main — Ia_Argent

Bienvenue sur le projet **Ia_Argent**. Cette suite logicielle modulaire en Python fournit tous les outils nécessaires pour concevoir, piloter et automatiser une flotte d'avatars et d'influenceurs virtuels.

---

## ⚡ 1. Prérequis & Installation

### A. Rapatrier les dépendances Python
Dans un terminal PowerShell ou Bash situé à la racine du dossier :

```powershell
# 1. (Optionnel mais recommandé) Créer et activer un environnement virtuel
python -m venv .venv
.\.venv\Scripts\Activate.ps1

# 2. Installer les paquets requis
pip install -r requirements.txt
```

> **Note** : Le projet a été conçu avec un système de secours autonome (*zero-crash fallback*). Vous pouvez déjà lancer le programme `main.py` même sans avoir installé tous les paquets externes !

---

## 🔑 2. Configuration des Clés d'API (`.env`)

Copiez le modèle `.env.example` en un fichier `.env` :

```powershell
cp .env.example .env
```

Éditez le fichier `.env` selon vos besoins :
- **`GEMINI_API_KEY`** : Clé Google AI Studio gratuite pour alimenter le générateur de légendes et l'agent conversationnel intelligent.
- **`REPLICATE_API_TOKEN`** / **`COMFYUI_URL`** : Pour connecter votre pipeline de génération Flux / SDXL / LoRA.
- **`FUNNEL_DESTINATION_URL`** : L'URL de destination de vos abonnés (ex. Fanvue, OnlyFans, Patreon, boutique de merch).
- **`DISCLAIMER_ENABLED`** : `true` pour ajouter automatiquement la mention légale obligatoire (Loi Influenceurs n° 2023-451).

---

## 🎮 3. Lancer la Plateforme

### Mode Menu Interactif
Exécutez simplement sans argument pour ouvrir le tableau de bord :
```powershell
python main.py
```

### Mode Ligne de Commande (CLI)

1. **Lister les avatars disponibles** :
   ```powershell
   python main.py characters
   ```

2. **Générer un prompt photographique ultra-réaliste** :
   ```powershell
   # Pour l'avatar masculin REVO en virée nocturne :
   python main.py prompt -c revo -s night_drive

   # Pour Luna au format Story / Reel (9:16) :
   python main.py prompt -c luna -s morning_coffee -r story_9_16
   ```

3. **Générer un calendrier éditorial complet (7 jours)** :
   ```powershell
   python main.py plan -c revo -d 7
   ```
   *Les posts et légendes sont automatiquement sauvegardés dans `data/schedule.json`.*

4. **Tester le tunnel de conversion DM en direct** :
   ```powershell
   python main.py chat -c luna
   ```

5. **Auditer la configuration système** :
   ```powershell
   python main.py check-env
   ```

---

## 📁 4. Ajouter un Nouveau Personnage

Pour créer un nouvel avatar, créez simplement un sous-dossier dans `characters/<id_du_personnage>/` contenant :
1. **`profile.json`** : Âge, traits de visage, style vestimentaire, palette de couleurs, voix de marque.
2. **`prompt_templates.json`** : Prompt de base, prompts négatifs et scénarios spécifiques.

Le moteur détectera immédiatement votre nouvel avatar sans nécessiter la moindre ligne de code supplémentaire !
