#!/usr/bin/env python3
"""Serveur MCP du Bistrot du Coin : deux outils de réservation.

Python standard uniquement (aucune installation). opencode le lance tout seul (voir opencode.json) et lui parle
en JSON-RPC sur l'entrée et la sortie standard, selon le protocole MCP.
"""

import json
import re
import sys
import unicodedata
from pathlib import Path

FICHIER = Path(__file__).resolve().parent.parent / "donnees" / "reservations.json"

# Nombre de couverts par service ; un service absent = restaurant fermé.
CAPACITE = {
    ("mardi", "midi"): 20, ("mardi", "soir"): 14, ("mercredi", "midi"): 8, ("mercredi", "soir"): 16,
    ("jeudi", "midi"): 12, ("jeudi", "soir"): 10, ("vendredi", "midi"): 6, ("vendredi", "soir"): 0,
    ("samedi", "soir"): 2, ("dimanche", "midi"): 9,
}

OUTILS = [
    {
        "name": "places_disponibles",
        "description": "Vérifie s'il reste assez de places pour un groupe, un jour de la semaine et une heure "
                       "(ex. jour='samedi', heure='20h', personnes=4).",
        "inputSchema": {"type": "object", "properties": {
            "jour": {"type": "string", "description": "jour de la semaine, ex. 'mardi'"},
            "heure": {"type": "string", "description": "heure souhaitée, ex. '20h30'"},
            "personnes": {"type": "integer", "description": "nombre de personnes"}},
            "required": ["jour", "heure", "personnes"]},
    },
    {
        "name": "reserver",
        "description": "Enregistre une réservation et renvoie son numéro. À utiliser seulement si le client demande "
                       "explicitement de réserver et après avoir vérifié les places.",
        "inputSchema": {"type": "object", "properties": {
            "nom": {"type": "string", "description": "nom du client"},
            "jour": {"type": "string"}, "heure": {"type": "string"},
            "personnes": {"type": "integer"}},
            "required": ["nom", "jour", "heure", "personnes"]},
    },
]


def _jour(texte):
    texte = unicodedata.normalize("NFKD", str(texte)).encode("ascii", "ignore").decode().lower()
    for jour in ("lundi", "mardi", "mercredi", "jeudi", "vendredi", "samedi", "dimanche"):
        if jour in texte:
            return jour
    return texte.strip()


def _service(heure):
    nombres = re.findall(r"\d+", str(heure))
    return "midi" if nombres and int(nombres[0]) < 16 else "soir"


def _reservations():
    try:
        return json.loads(FICHIER.read_text(encoding="utf-8"))
    except (OSError, ValueError):
        return []


def _libres(jour, service):
    pris = sum(r["personnes"] for r in _reservations() if r["jour"] == jour and r["service"] == service)
    return CAPACITE[(jour, service)] - pris


def places_disponibles(jour, heure, personnes):
    jour, service, personnes = _jour(jour), _service(heure), int(personnes)
    if (jour, service) not in CAPACITE:
        return f"Le restaurant est fermé {jour} {service}."
    libres = _libres(jour, service)
    if libres >= personnes:
        return f"Oui : il reste {libres} places {jour} {service}."
    return f"Non : complet pour {personnes} personnes {jour} {service} (il reste {libres} places)."


def reserver(nom, jour, heure, personnes):
    jour, service, personnes = _jour(jour), _service(heure), int(personnes)
    if (jour, service) not in CAPACITE or _libres(jour, service) < personnes:
        return "Réservation impossible : " + places_disponibles(jour, heure, personnes)
    liste = _reservations()
    numero = f"BC-{len(liste) + 1:03d}"
    liste.append({"numero": numero, "nom": nom, "jour": jour, "heure": heure, "service": service,
                  "personnes": personnes})
    FICHIER.write_text(json.dumps(liste, ensure_ascii=False, indent=1), encoding="utf-8")
    return f"Réservation confirmée : {numero}, {nom}, {personnes} personnes, {jour} à {heure}."


def repondre(requete):
    methode, params = requete.get("method"), requete.get("params") or {}
    if methode == "initialize":
        return {"protocolVersion": params.get("protocolVersion", "2025-06-18"),
                "capabilities": {"tools": {}}, "serverInfo": {"name": "bistrot", "version": "1.0"}}
    if methode == "tools/list":
        return {"tools": OUTILS}
    if methode == "tools/call":
        fonctions = {"places_disponibles": places_disponibles, "reserver": reserver}
        try:
            texte = fonctions[params["name"]](**(params.get("arguments") or {}))
            erreur = False
        except Exception as exc:  # l'erreur est renvoyée au modèle, qui peut corriger son appel
            texte, erreur = f"Erreur : {exc}", True
        return {"content": [{"type": "text", "text": texte}], "isError": erreur}
    if methode == "ping":
        return {}
    raise KeyError(methode)


def main():
    for ligne in sys.stdin:
        if not ligne.strip():
            continue
        requete = json.loads(ligne)
        if "id" not in requete:  # notification : pas de réponse
            continue
        try:
            reponse = {"jsonrpc": "2.0", "id": requete["id"], "result": repondre(requete)}
        except KeyError as exc:
            reponse = {"jsonrpc": "2.0", "id": requete["id"],
                       "error": {"code": -32601, "message": f"Méthode inconnue : {exc}"}}
        sys.stdout.write(json.dumps(reponse, ensure_ascii=False) + "\n")
        sys.stdout.flush()


if __name__ == "__main__":
    main()
