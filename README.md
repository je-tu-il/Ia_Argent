# 💰 Plateforme d'Automatisation & Monétisation d'Avatars IA (Ia_Argent)

> **Suite logicielle et cadre stratégique** pour la conception, la génération cohérente, la planification éditoriale et la conversion d'audience pour influenceurs et mannequins virtuels d'intelligence artificielle.

---

## 🏗️ Architecture du Projet

```text
Ia_Argent/
├── main.py                     # Console centrale de commande (CLI & Menu interactif)
├── requirements.txt            # Dépendances Python
├── .env.example                # Modèle de configuration des clés API
├── .gitignore                  # Protection des clés et logs
├── config/
│   ├── __init__.py
│   └── settings.py             # Gestionnaire de configuration centralisée
├── characters/                 # Registre modulaire des avatars IA
│   ├── revo/                   # Avatar masculin Streetwear (issu de unnamed.png)
│   │   ├── profile.json        # Caractéristiques physiques, vêtements, voix de marque
│   │   └── prompt_templates.json # Prompts 35mm, négatifs et scènes clés
│   └── luna/                   # Modèle lifestyle & bien-être (issu du guide PDF)
│       ├── profile.json
│       └── prompt_templates.json
├── src/
│   ├── generator/              # Moteur d'ingénierie de prompts & payloads ComfyUI
│   ├── planner/                # Générateur de calendrier & légendes (IA / Gemini)
│   ├── agent/                  # Agent conversationnel DM & Funnel de conversion
│   └── publisher/              # Planificateur de posts et file d'attente
├── data/
│   ├── generated/              # Dossier de réception des visuels et vidéos
│   ├── chats/                  # Historiques des conversations DM par utilisateur
│   ├── exports/                # Exports CSV des calendriers de publication
│   └── schedule.json           # File d'attente active des publications
├── docs/
│   ├── METHOD_SUMMARY.md       # Synthèse des 8 étapes du guide "AI Girl Method"
│   ├── REVO_SPEC.md            # Fiche technique d'identité visuelle de REVO
│   └── SETUP_GUIDE.md          # Guide pas à pas d'installation et démarrage
├── AI GIRL METHOD.pdf          # Playbook stratégique et technique original
└── unnamed.png                 # Planche de référence originale de REVO
```

---

## 🚀 Démarrage Immédiat

### 1. Lancement du Tableau de Bord Interactif
```powershell
python main.py
```

### 2. Commandes Directes (CLI)

- **Lister les avatars existants** :
  ```powershell
  python main.py characters
  ```

- **Générer un prompt photoréaliste calibré** :
  ```powershell
  python main.py prompt -c revo -s street_candid
  python main.py prompt -c luna -s morning_coffee -r story_9_16
  ```

- **Générer un calendrier éditorial avec légendes** :
  ```powershell
  python main.py plan -c luna -d 7
  ```

- **Tester le simulateur de messagerie privée (Tunnel de vente)** :
  ```powershell
  python main.py chat -c luna
  ```

- **Vérifier l'environnement et les clés API** :
  ```powershell
  python main.py check-env
  ```

---

## 📖 Documentation Détaillée

- 📘 [Synthèse Opérationnelle AI Girl Method](docs/METHOD_SUMMARY.md) : Analyse complète des étapes clés de monétisation, motion control, préchauffage algorithmique et passage à l'échelle.
- 🕶️ [Fiche Technique REVO Influencer](docs/REVO_SPEC.md) : Guide de cohérence esthétique pour l'avatar streetwear masculin.
- 🛠️ [Guide d'Installation et Configuration](docs/SETUP_GUIDE.md) : Détail des variables d'environnement et connexions API.

---

## ⚖️ Conformité Légale (France & UE)

1. **Loi n° 2023-451 (France)** : Toute publication générée par intelligence artificielle doit obligatoirement comporter la mention apparente **"Images virtuelles"** ou **"Généré par intelligence artificielle"**. Le projet intègre ce bandeau par défaut dans tous les calendriers.
2. **Droit à l'image & RGPD** : Les prompts et personnages sont synthétiques et ne doivent en aucun cas répliquer des personnes existantes sans consentement écrit.
