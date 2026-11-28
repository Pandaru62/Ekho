# Ekho

Ekho est une application d’apprentissage des langues par l’audio. Le premier
module s’adresse aux francophones qui apprennent le grec. Son vocabulaire se
trouve dans `data/fr-el/`, où `fr` désigne la langue source et `el` la langue cible.

## Installation

Prérequis pour le développement : Python 3.13 et uv. Pour générer un MP3,
installez aussi FFmpeg et assurez-vous que `ffmpeg` et `ffprobe` sont dans le
`PATH`. La synthèse vocale utilise Edge TTS et nécessite un accès Internet pour
les extraits qui ne sont pas encore en cache.

```powershell
uv sync --locked
uv run --locked python session.py
```

`uv sync --locked` crée ou synchronise `.venv` à partir de `uv.lock`, outils de
développement compris. Le script produit `session_grec.mp3` et stocke les
extraits réutilisables dans `cache/`.

## Développement

```powershell
uv run --locked ruff check .
uv run --locked pytest
```

La suite Pytest ne contient encore aucun test.
