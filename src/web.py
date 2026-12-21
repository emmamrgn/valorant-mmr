import base64

import requests
from flask import Blueprint, current_app, render_template, request

from src.mmr_markov import build_mmr_graph

mmr_web = Blueprint("mmr_web", __name__, template_folder="templates")

REGIONS = {
    "eu": "Europe",
    "na": "Amérique du Nord",
    "ap": "Asie-Pacifique",
    "kr": "Corée",
    "latam": "Amérique Latine",
    "br": "Brésil",
}


@mmr_web.route("/", methods=["GET", "POST"])
def calculator():
    name = request.form.get("name", "").strip()
    tag = request.form.get("tag", "").strip()
    region = request.form.get("region", "eu")
    error = None
    chart = None
    radiant_threshold = None
    status = 200

    if request.method == "POST":
        if not name or not tag or len(name) > 16 or len(tag) > 5 or "#" in name or "#" in tag:
            error = "Entre un Riot ID valide : un pseudo (16 caractères max) et un tag (5 caractères max)."
            status = 400
        elif region not in REGIONS:
            error = "Sélectionne une région valide."
            status = 400
        else:
            try:
                image, radiant_threshold = build_mmr_graph(name, tag, region)
                chart = base64.b64encode(image.getvalue()).decode("ascii")
            except ValueError as exc:
                error = str(exc)
                status = 400
            except RuntimeError as exc:
                error = str(exc)
                status = 503
            except requests.exceptions.HTTPError:
                current_app.logger.warning("Erreur HTTP de l'API HenrikDev pour %s#%s", name, tag)
                error = "L'API Valorant n'a pas pu récupérer ce Riot ID. Vérifie le pseudo, le tag et la région."
                status = 502
            except (requests.exceptions.RequestException, ConnectionError, OSError):
                current_app.logger.warning("Erreur réseau lors du calcul MMR pour %s#%s", name, tag)
                error = "Problème réseau temporaire pendant la récupération des données. Réessaie dans quelques instants."
                status = 502
            except Exception:
                current_app.logger.exception("Erreur inattendue pendant le calcul MMR pour %s#%s", name, tag)
                error = "Une erreur inattendue est survenue pendant le calcul. Réessaie plus tard."
                status = 500
            else:
                current_app.logger.info(
                    "Graphique MMR généré pour %s#%s (%s), seuil Radiant : %s RR",
                    name,
                    tag,
                    region,
                    radiant_threshold,
                )

    return render_template(
        "mmr.html",
        name=name,
        tag=tag,
        region=region if region in REGIONS else "eu",
        regions=REGIONS,
        error=error,
        chart=chart,
        radiant_threshold=radiant_threshold,
    ), status
