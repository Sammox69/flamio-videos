#!/usr/bin/env python3
"""CRM de prospection Flamio (Instagram + TikTok).

Le fichier prospects.json est la seule source de vérité. Aucun envoi automatique :
l'outil prépare les messages, une personne les envoie à la main depuis l'appli.

Commandes :
  add       ajouter un prospect (refuse doublons et chaînes)
  check     vérifier un message contre les règles Flamio
  status    changer le statut d'un prospect
  fiche     générer la fiche d'envoi du jour (envois/AAAA-MM-JJ.md)
  stats     tableau de bord rapide
  list      lister les prospects (filtrable)
  ville     ville suivante dans la rotation
"""
import argparse
import datetime as dt
import json
import re
import sys
from pathlib import Path

ICI = Path(__file__).resolve().parent
CRM = ICI / "prospects.json"
VILLES = ICI / "villes.json"
ENVOIS = ICI / "envois"

PLATEFORMES = ("instagram", "tiktok")
STATUTS = (
    "a_contacter",   # trouvé, message prêt
    "contacte",      # 1er message envoyé
    "relance_1",     # relance J+3 envoyée
    "relance_2",     # relance J+7 envoyée (dernière)
    "repondu",       # a répondu, conversation en cours
    "interesse",     # veut en savoir plus / lien envoyé
    "essai",         # a démarré l'essai gratuit
    "client",        # abonné payant
    "refus",         # a dit non : ne plus jamais relancer
    "sans_reponse",  # aucune réponse après relance_2 : clos
    "ecarte",        # ne correspond pas à la cible
)
# Délai (jours) avant la relance suivante, à partir de la date du dernier contact.
RELANCES = {"contacte": ("relance_1", 3), "relance_1": ("relance_2", 4), "relance_2": ("sans_reponse", 5)}
LIMITE_JOUR = {"instagram": 20, "tiktok": 15}  # nouveaux 1ers messages par jour et par compte

# Règles de contenu (reprises de engine/PLAYBOOK.md et REGLES_v2.md)
INTERDITS = [
    (r"\bHT\b|hors[- ]taxes?|TVA", "jamais de HT / TVA"),
    (r"\b(49|79|99|129|149|1 ?490)\s?(€|euros?)", "ancien tarif"),
    (r"[ÉE]tincelle|Flamme\b|Brasier", "anciennes formules"),
    (r"anniversaire", "fonction anniversaire retirée"),
    (r"\+\s?\d+\s?%", "chiffre de résultat inventé"),
    (r"\b(tu|te|toi|ton|ta|tes|t')\b", "tutoiement interdit (vouvoiement)"),
    (r"garanti", "pas de garantie de résultat"),
    (r"https?://(?!flamioapp\.fr)", "aucun lien sauf flamioapp.fr"),
]
LONGUEUR_MAX = {"premier": 420, "relance": 260, "commentaire": 150}


def aujourd_hui():
    return dt.date.today().isoformat()


def charger():
    return json.loads(CRM.read_text(encoding="utf-8"))


def sauver(data):
    data["prospects"].sort(key=lambda p: (p["ajoute_le"], p["id"]))
    CRM.write_text(json.dumps(data, ensure_ascii=False, indent=2) + "\n", encoding="utf-8")


def normaliser_handle(h):
    h = h.strip()
    m = re.search(r"(?:instagram\.com|tiktok\.com)/@?([A-Za-z0-9._]+)", h)
    if m:
        h = m.group(1)
    return h.lstrip("@").lower().rstrip("/")


def url_profil(plateforme, handle):
    return f"https://www.instagram.com/{handle}/" if plateforme == "instagram" else f"https://www.tiktok.com/@{handle}"


def verifier_message(texte, genre="premier"):
    """Renvoie la liste des problèmes (vide = conforme)."""
    pb = []
    for motif, raison in INTERDITS:
        if re.search(motif, texte, flags=re.IGNORECASE if raison != "jamais de HT / TVA" else 0):
            pb.append(raison)
    if re.search(r"30\s?(€|euros?)", texte) and genre == "premier":
        pb.append("pas de prix dans un 1er message (seulement si le prospect demande)")
    if len(texte) > LONGUEUR_MAX[genre]:
        pb.append(f"trop long ({len(texte)} > {LONGUEUR_MAX[genre]} caractères)")
    if genre == "premier" and "?" not in texte:
        pb.append("le 1er message doit finir par une question simple")
    return pb


def cmd_add(a):
    data = charger()
    handle = normaliser_handle(a.handle)
    villes = json.loads(VILLES.read_text(encoding="utf-8"))
    nom_bas = f"{a.nom} {handle}".lower()
    for chaine in villes["exclure_chaines"]:
        if chaine.replace("'", "") in nom_bas.replace("'", ""):
            sys.exit(f"REFUSÉ : {a.nom} ressemble à une chaîne ({chaine}).")
    for p in data["prospects"]:
        if p["plateforme"] == a.plateforme and p["handle"] == handle:
            sys.exit(f"DOUBLON : @{handle} ({a.plateforme}) existe déjà, statut {p['statut']}.")
        if a.nom.strip().lower() == p["nom"].lower() and a.ville.lower() == p["ville"].lower():
            print(f"ATTENTION : même commerce déjà présent sur {p['plateforme']} (@{p['handle']}). "
                  "Il est ajouté mais ne sera contacté que sur une seule plateforme.")
    pb = verifier_message(a.message, "premier")
    if pb and not a.force:
        sys.exit("MESSAGE NON CONFORME : " + " ; ".join(pb))
    nid = max([p["id"] for p in data["prospects"]] or [0]) + 1
    data["prospects"].append({
        "id": nid,
        "plateforme": a.plateforme,
        "handle": handle,
        "url": url_profil(a.plateforme, handle),
        "nom": a.nom.strip(),
        "ville": a.ville.strip(),
        "metier": a.metier,
        "abonnes": a.abonnes,
        "score": a.score,
        "accroche": a.accroche or "",
        "message": a.message.strip(),
        "commentaire": (a.commentaire or "").strip(),
        "statut": "a_contacter",
        "ajoute_le": aujourd_hui(),
        "dernier_contact": None,
        "historique": [],
        "notes": a.notes or "",
    })
    sauver(data)
    print(f"OK #{nid} @{handle} ({a.plateforme}, {a.ville}, score {a.score})")


def trouver(data, ident):
    ident = str(ident)
    for p in data["prospects"]:
        if str(p["id"]) == ident or p["handle"] == normaliser_handle(ident):
            return p
    sys.exit(f"Prospect introuvable : {ident}")


def cmd_status(a):
    data = charger()
    p = trouver(data, a.prospect)
    if a.statut not in STATUTS:
        sys.exit(f"Statut inconnu. Choix : {', '.join(STATUTS)}")
    ancien = p["statut"]
    p["statut"] = a.statut
    if a.statut in ("contacte", "relance_1", "relance_2"):
        p["dernier_contact"] = aujourd_hui()
    p["historique"].append({"date": aujourd_hui(), "de": ancien, "vers": a.statut, "note": a.note or ""})
    if a.note:
        p["notes"] = (p["notes"] + " | " if p["notes"] else "") + f"{aujourd_hui()}: {a.note}"
    sauver(data)
    print(f"#{p['id']} @{p['handle']} : {ancien} -> {a.statut}")


def relances_dues(data, jour):
    dues = []
    for p in data["prospects"]:
        if p["statut"] in RELANCES and p["dernier_contact"]:
            suivant, delai = RELANCES[p["statut"]]
            echeance = dt.date.fromisoformat(p["dernier_contact"]) + dt.timedelta(days=delai)
            if echeance <= jour:
                dues.append((p, suivant))
    return dues


RELANCE_TXT = {
    "relance_1": "Bonjour, je me permets de vous relancer au cas où mon message serait passé inaperçu 🙂 "
                 "Est-ce que vous faites déjà quelque chose pour faire revenir vos clients ?",
    "relance_2": "Dernier petit message, promis ! Si un jour vous voulez tester une carte de fidélité "
                 "par QR code (sans appli pour vos clients), l'essai est gratuit 1 mois sur flamioapp.fr. "
                 "Bonne continuation !",
}


def cmd_fiche(a):
    data = charger()
    jour = dt.date.fromisoformat(a.date) if a.date else dt.date.today()
    lignes = [f"# Prospection Flamio · {jour.isoformat()}", "",
              "Envoi **à la main** depuis le compte flamioapp (jamais d'outil d'envoi automatique : "
              "risque de blocage du compte). Après chaque envoi, mettre à jour le statut :",
              "`python3 prospection/prospect.py status <id> contacte`", ""]
    total = 0
    deja = {(p["nom"].lower(), p["ville"].lower()) for p in data["prospects"]
            if p["statut"] not in ("a_contacter", "ecarte")}
    for plat in PLATEFORMES:
        nouveaux = [p for p in data["prospects"] if p["plateforme"] == plat and p["statut"] == "a_contacter"
                    and (p["nom"].lower(), p["ville"].lower()) not in deja]
        nouveaux.sort(key=lambda p: -p["score"])
        nouveaux = nouveaux[:LIMITE_JOUR[plat]]
        lignes += [f"## {plat.capitalize()} · nouveaux messages ({len(nouveaux)}/{LIMITE_JOUR[plat]} max)", ""]
        if not nouveaux:
            lignes += ["_Rien à envoyer._", ""]
        for p in nouveaux:
            total += 1
            lignes += [f"### #{p['id']} · {p['nom']} ({p['ville']}) · score {p['score']}/10",
                       f"Profil : {p['url']}  ",
                       f"Pourquoi lui : {p['accroche'] or '-'}", ""]
            if p["commentaire"]:
                lignes += ["1. Liker 2 publications récentes, puis commenter la dernière :", "",
                           f"> {p['commentaire']}", "", "2. Envoyer en message privé :", ""]
            lignes += ["```", p["message"], "```", ""]
    dues = relances_dues(data, jour)
    lignes += [f"## Relances dues ({len(dues)})", ""]
    if not dues:
        lignes += ["_Aucune relance aujourd'hui._", ""]
    for p, suivant in dues:
        if suivant == "sans_reponse":
            lignes += [f"- #{p['id']} @{p['handle']} : pas de réponse après 2 relances → "
                       f"`status {p['id']} sans_reponse` (ne plus écrire)"]
            continue
        total += 1
        lignes += [f"### #{p['id']} · {p['nom']} ({p['plateforme']}) → {suivant}", f"Profil : {p['url']}", "",
                   "```", RELANCE_TXT[suivant], "```", ""]
    chauds = [p for p in data["prospects"] if p["statut"] in ("repondu", "interesse")]
    lignes += ["", f"## Conversations à suivre ({len(chauds)})", ""]
    for p in chauds:
        lignes += [f"- #{p['id']} {p['nom']} ({p['plateforme']}, @{p['handle']}) : {p['statut']} · {p['notes'][-160:]}"]
    ENVOIS.mkdir(exist_ok=True)
    sortie = ENVOIS / f"{jour.isoformat()}.md"
    sortie.write_text("\n".join(lignes) + "\n", encoding="utf-8")
    print(f"{sortie} : {total} message(s) à envoyer")


def cmd_stats(a):
    data = charger()
    ps = data["prospects"]
    print(f"{len(ps)} prospects")
    for plat in PLATEFORMES:
        sous = [p for p in ps if p["plateforme"] == plat]
        compte = {s: sum(1 for p in sous if p["statut"] == s) for s in STATUTS}
        contactes = sum(v for k, v in compte.items() if k not in ("a_contacter", "ecarte"))
        reponses = sum(compte[k] for k in ("repondu", "interesse", "essai", "client", "refus"))
        taux = f"{100 * reponses / contactes:.0f} %" if contactes else "-"
        print(f"\n{plat} : {len(sous)} · contactés {contactes} · taux de réponse {taux}")
        print("  " + " · ".join(f"{k} {v}" for k, v in compte.items() if v))
    villes = {}
    for p in ps:
        villes[p["ville"]] = villes.get(p["ville"], 0) + 1
    print("\nVilles : " + ", ".join(f"{v} {n}" for v, n in sorted(villes.items(), key=lambda x: -x[1])))


def cmd_list(a):
    for p in charger()["prospects"]:
        if a.statut and p["statut"] != a.statut:
            continue
        if a.plateforme and p["plateforme"] != a.plateforme:
            continue
        if a.ville and p["ville"].lower() != a.ville.lower():
            continue
        print(f"#{p['id']:<4} {p['plateforme']:<9} @{p['handle']:<26} {p['ville']:<14} "
              f"{p['statut']:<12} score {p['score']}")


def cmd_check(a):
    pb = verifier_message(a.texte, a.genre)
    print("CONFORME" if not pb else "NON CONFORME : " + " ; ".join(pb))
    sys.exit(1 if pb else 0)


def cmd_ville(a):
    rot = json.loads(VILLES.read_text(encoding="utf-8"))["rotation"]
    ps = charger()["prospects"]
    compte = {v: sum(1 for p in ps if p["ville"].lower() == v.lower()) for v in rot}
    # la ville la moins prospectée, dans l'ordre de la rotation
    print(min(rot, key=lambda v: (compte[v], rot.index(v))))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    sp = ap.add_subparsers(dest="cmd", required=True)
    s = sp.add_parser("add")
    s.add_argument("--plateforme", choices=PLATEFORMES, required=True)
    s.add_argument("--handle", required=True)
    s.add_argument("--nom", required=True)
    s.add_argument("--ville", required=True)
    s.add_argument("--metier", required=True)
    s.add_argument("--abonnes", type=int, default=None)
    s.add_argument("--score", type=int, required=True, choices=range(0, 11))
    s.add_argument("--accroche", help="le détail précis vu sur le profil qui justifie le message")
    s.add_argument("--message", required=True)
    s.add_argument("--commentaire")
    s.add_argument("--notes")
    s.add_argument("--force", action="store_true")
    s.set_defaults(f=cmd_add)
    s = sp.add_parser("status")
    s.add_argument("prospect", help="id ou handle")
    s.add_argument("statut")
    s.add_argument("--note")
    s.set_defaults(f=cmd_status)
    s = sp.add_parser("fiche")
    s.add_argument("--date")
    s.set_defaults(f=cmd_fiche)
    s = sp.add_parser("stats")
    s.set_defaults(f=cmd_stats)
    s = sp.add_parser("list")
    s.add_argument("--statut")
    s.add_argument("--plateforme")
    s.add_argument("--ville")
    s.set_defaults(f=cmd_list)
    s = sp.add_parser("check")
    s.add_argument("texte")
    s.add_argument("--genre", choices=list(LONGUEUR_MAX), default="premier")
    s.set_defaults(f=cmd_check)
    s = sp.add_parser("ville")
    s.set_defaults(f=cmd_ville)
    a = ap.parse_args()
    a.f(a)


if __name__ == "__main__":
    main()
