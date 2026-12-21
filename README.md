# Bot Discord — suivi du MMR Valorant

Bot Discord centré sur la commande `/mmr`, qui affiche l'historique MMR d'un joueur et une projection statistique par chaîne de Markov d'ordre 2.

## Installation

```bash
pip install -r requirements.txt
```

Créer un fichier `.env` à la racine avec les variables suivantes :

| Variable | Requise | Description |
|---|---|---|
| `TOKEN` | Oui | Token du bot Discord |
| `HENRIKDEV_API_KEY` | Oui | Clé API HenrikDev pour récupérer les données Valorant |

Puis démarrer le bot :

```bash
python main.py
```

## Commande

| Commande | Description |
|---|---|
| `/mmr <pseudo> <région>` | Affiche le MMR d'un Riot ID au format `Pseudo#Tag`, avec le rang et une projection statistique. Disponible une fois par semaine et par membre. |

Régions disponibles : Europe, Amérique du Nord, Asie-Pacifique, Corée, Amérique Latine et Brésil.

Le MMR affiché est une approximation statistique : Riot ne publie pas la formule exacte. Le bot utilise aussi le classement régional pour estimer le seuil Radiant.

## Fichiers principaux

- `main.py` : lance le bot et charge la commande MMR.
- `cogs/mmr_markov.py` : récupère les données HenrikDev et génère le graphique de progression.
- `requirements.txt` : dépendances du bot.
