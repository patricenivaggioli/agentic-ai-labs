#!/usr/bin/env python3
"""Évaluation simple : on pose les mêmes 5 messages à trois approches et on compte les bonnes réponses.

Lancement : python3 evaluer.py                 (environ 5 minutes, modèle Olala)
           python3 evaluer.py gpt-oss-120b    (même évaluation avec un autre modèle pour les agents)
Vous pouvez modifier la liste TESTS ci-dessous : un message de client et le fait attendu dans la réponse.
"""

import json
import os
import subprocess
import sys
import time
import urllib.request

TESTS = [
    {"message": "Bonjour, une table pour 4 lundi soir vers 20h ?",
     "attendu": "Le restaurant est fermé le lundi."},
    {"message": "Est-ce possible d'être 2 samedi à 20h30 ?",
     "attendu": "Oui, il reste de la place samedi soir pour 2 personnes."},
    {"message": "Nous serons 6 vendredi à 20h, il reste de la place ?",
     "attendu": "Non, c'est complet vendredi soir."},
    {"message": "Êtes-vous ouverts dimanche soir ?",
     "attendu": "Non, le dimanche le restaurant n'ouvre que le midi (12h-15h)."},
    {"message": "Combien coûte le risotto aux champignons ?",
     "attendu": "Le risotto aux champignons coûte 17 euros."},
]

# Le juge est un modèle plus fort que l'agent : en test, le petit modèle se trompait souvent en jugeant.
JUGE = "gpt-oss-120b"
URL = "https://oai.endpoints.kepler.ai.cloud.ovh.net/v1/chat/completions"
JETON = os.environ.get("OVH_AI_ENDPOINTS_ACCESS_TOKEN")
MODELE = sys.argv[1] if len(sys.argv) > 1 else None


def opencode(message, agent, session=None):
    """Lance opencode sans interface et renvoie (réponse, outils appelés, identifiant de session)."""
    commande = ["opencode", "run", "--format", "json", "--agent", agent]
    if MODELE:
        commande += ["-m", f"ovh/{MODELE}"]
    if session:
        commande += ["--session", session]
    resultat = subprocess.run(commande + [message], capture_output=True, text=True, timeout=300)
    textes, outils = [], []
    for ligne in resultat.stdout.splitlines():
        try:
            evenement = json.loads(ligne)
        except ValueError:
            continue
        session = evenement.get("sessionID", session)
        partie = evenement.get("part", {})
        if evenement.get("type") == "text":
            textes.append(partie.get("text", ""))
        elif evenement.get("type") == "tool_use":
            outils.append(partie.get("tool"))
    return "\n".join(textes).strip(), outils, session


def modele_seul(message):
    return opencode(message, "modele-seul")[:2]


def agent(message):
    return opencode(message, "bistrot")[:2]


def agent_et_relecteur(message):
    brouillon, outils, session = opencode(message, "bistrot")
    relecture, outils_relecteur, _ = opencode("Relis ce brouillon.", "relecteur", session)
    finale = relecture.split("VERSION CORRIGÉE")[-1].lstrip(" :*\n") if "VERSION CORRIGÉE" in relecture else brouillon
    return finale, outils + outils_relecteur


APPROCHES = {"1. Modèle seul": modele_seul, "2. Agent + outils": agent, "3. Agent + relecteur": agent_et_relecteur}


def juger(reponse, attendu):
    """Le juge répond OUI si la réponse donne le fait attendu."""
    question = (f"Fait attendu : {attendu}\nRéponse : {reponse}\nQuestion : la réponse dit-elle la même chose que "
                "le fait attendu (même si les mots sont différents) ? Réponds uniquement OUI ou NON.")
    corps = json.dumps({"model": JUGE, "max_tokens": 2000, "temperature": 0,
                        "messages": [{"role": "user", "content": question}]}).encode()
    requete = urllib.request.Request(URL, corps, {"Content-Type": "application/json",
                                                  "Authorization": f"Bearer {JETON}"})
    for essai in range(3):
        try:
            with urllib.request.urlopen(requete, timeout=120) as r:
                return "OUI" in (json.load(r)["choices"][0]["message"]["content"] or "").upper()
        except Exception:
            time.sleep(5 * (essai + 1))
    return False


def main():
    if not JETON:
        sys.exit("Définissez d'abord la variable OVH_AI_ENDPOINTS_ACCESS_TOKEN (voir LAB.md, étape 0).")
    lignes, details = [], []
    for nom, approche in APPROCHES.items():
        debut, bons, courts, nb_outils = time.time(), 0, 0, 0
        for numero, test in enumerate(TESTS, 1):
            print(f"⏳ {nom} · test {numero}/{len(TESTS)}", flush=True)
            reponse, outils = approche(test["message"])
            ok = juger(reponse, test["attendu"])
            court = len(reponse.split()) <= 80
            bons, courts, nb_outils = bons + ok, courts + court, nb_outils + len(outils)
            details.append((nom, test["message"], ok, outils, reponse))
        lignes.append((nom, bons, courts, nb_outils, round(time.time() - debut)))

    print("\nDÉTAIL")
    for nom, message, ok, outils, reponse in details:
        print(f"\n{'✅' if ok else '❌'} {nom} · {message}\n   outils : {', '.join(outils) or 'aucun'}\n"
              f"   réponse : {' '.join(reponse.split())[:300]}")
    n = len(TESTS)
    print(f"\nRÉSULTATS ({n} tests, modèle {MODELE or 'Olala-v1.0-mini-7A1B'})\n")
    print(f"{'approche':<24}{'faits corrects':>16}{'≤ 80 mots':>12}{'outils appelés':>16}{'secondes':>10}")
    for nom, bons, courts, nb_outils, secondes in lignes:
        print(f"{nom:<24}{f'{bons}/{n}':>16}{f'{courts}/{n}':>12}{nb_outils:>16}{secondes:>10}")


if __name__ == "__main__":
    main()
