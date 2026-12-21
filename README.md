# Bot Discord — suivi du classement Valorant

Bot Discord centré sur la commande `/mmr`, qui affiche l'historique compétitif d'un joueur (ELO fourni par l'API, proxy du rang visible) et une simulation statistique par chaîne de Markov d'ordre 2.

## Installation

```bash
python3 -m venv .venv
source .venv/bin/activate
python -m pip install -r requirements.txt
```

Créer un fichier `.env` à la racine. `HENRIKDEV_API_KEY` est nécessaire pour les interfaces web et de bureau ; `TOKEN` est nécessaire uniquement pour le bot Discord.

| Variable | Requise | Description |
|---|---|---|
| `TOKEN` | Bot uniquement | Token du bot Discord |
| `GUILD_ID` | Bot uniquement | Identifiant numérique du serveur Discord où synchroniser `/mmr` |
| `HENRIKDEV_API_KEY` | Oui | Clé API HenrikDev pour récupérer les données Valorant |

Puis démarrer le bot :

```bash
python main.py
```

### Interface web

Pour lancer uniquement le calculateur web, sans démarrer le bot Discord :

```bash
.venv/bin/python web_app.py
```

Ouvre ensuite `http://127.0.0.1:8080/` dans ton navigateur.

### Application de bureau

Installer Tkinter si nécessaire (Debian/Ubuntu), puis lancer l'application depuis l'environnement virtuel activé :

```bash
sudo apt install python3-tk
.venv/bin/python desktop.py
```

La route `/health` reste disponible quand le bot est lancé avec `python main.py`.

## Commande

| Commande | Description |
|---|---|
| `/mmr <pseudo> <région>` | Affiche l'historique compétitif fourni par l'API et sa simulation statistique pour un Riot ID au format `Pseudo#Tag`. Le MMR caché n'est pas accessible. Disponible une fois par semaine et par membre. |

Régions disponibles : Europe, Amérique du Nord, Asie-Pacifique, Corée, Amérique Latine et Brésil.

Le MMR caché n'est pas exposé par l'API et Riot ne publie pas sa formule exacte. Le graphique utilise l'ELO compétitif fourni par HenrikDev comme proxy du rang visible et compare son historique à une simulation Markov. Les rangs visibles des autres joueurs ne permettent pas de recalibrer ce proxy en MMR caché.

Références : [Riot — calcul du Rank Rating](https://support.riotgames.com/en-us/valorant/gameplay/how-rank-rating-rr-is-calculated/) et [HenrikDev — historique MMR](https://docs.henrikdev.xyz/api-reference/valorant/get-mmr-history-by-puuid-v2). Le seuil Radiant régional est récupéré séparément depuis le classement.

## Fichiers principaux

- `main.py` : lance le bot et charge la commande MMR.
- `web_app.py` : lance le calculateur web sans le bot Discord.
- `desktop.py` : lance l'application graphique de bureau.
- `src/web.py` : traite le formulaire du calculateur web.
- `src/mmr_markov.py` : récupère les données HenrikDev et génère le graphique de progression.
- `requirements.txt` : dépendances du bot.
