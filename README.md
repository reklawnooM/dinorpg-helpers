# dinorpg-helpers

Outils pour extraire, visualiser et suivre la progression des compétences de [DinoRPG](https://dinorpg.eternaltwin.org) (version Eternaltwin).

## Fichiers

### Scripts

| Fichier | Rôle |
|---|---|
| `extract_skills.py` | Extrait les compétences depuis le code source du jeu → `skill_data.json` + `skill_map.json` |
| `generate_html.py` | Génère `dinorpg_arbre.html` à partir de `skill_data.json` |
| `fetch_dinoz.py` | Récupère la progression d'un compte via l'API → fichier importable dans la page |

### Pages HTML

| Fichier | Rôle |
|---|---|
| `dinorpg_arbre.html` | Arbre des compétences interactif avec tracker de progression par dinoz |
| `xp_dinorpg.html` | Visualisation de la rentabilité XP par lieu et par niveau |

### Données

| Fichier | Rôle |
|---|---|
| `skill_data.json` | 216 compétences structurées (généré par `extract_skills.py`) |
| `skill_map.json` | Dictionnaire `id numérique → nom français` (généré par `extract_skills.py`) |
| `xp_data.json` | Tableaux d'XP par lieu (DINOLAND, ILES, JUNGLE…) et par niveau |

## Prérequis

- Python 3.10+
- `pip install requests`
- Le repo [eternaltwin/dinoRPG](https://github.com/eternaltwin/dinoRPG) cloné quelque part

## Workflows

### Mettre à jour les données de compétences

```bash
python3 extract_skills.py
# Optionnel : chemin custom vers le repo avec l'option --dinorpg-source-path, par défaut c'est ../eternaltwin/dinoRPG
python3 extract_skills.py --dinorpg-source-path /chemin/vers/dinoRPG
```

Génère `skill_data.json` et `skill_map.json`.

### Regénérer la page arbre des compétences

```bash
python3 generate_html.py
```

Lit `skill_data.json` et écrit `dinorpg_arbre.html`. À relancer après chaque `extract_skills.py`.

### Importer sa progression depuis l'API

```bash
python3 fetch_dinoz.py skills --session <valeur_du_cookie>
```

Le cookie `__Host-drpg-session` se lit dans Firefox : F12 → Stockage → Cookies.

Génère `dinorpg_store.json`, importable via le bouton **↑ Importer** dans `dinorpg_arbre.html`.

```bash
# Optionnel : instance locale
python3 fetch_dinoz.py skills --host http://localhost:8081 --session <cookie>
```

## Licence

[AGPL-3.0](LICENSE)
