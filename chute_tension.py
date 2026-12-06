#!/usr/bin/env python3
"""
chute_tension.py - Calcul de la chute de tension d'un circuit électrique
domestique (monophasé 230 V ou triphasé 400 V) et choix de la section.

Formule (guide UTE C 15-105, méthode simplifiée, cos phi = 1 par défaut) :
    monophasé : dU = 2 * rho * L * I * cos(phi) / S
    triphasé  : dU = sqrt(3) * rho * L * I * cos(phi) / S
avec rho = 0,0225 ohm.mm²/m pour le cuivre (résistivité en service, 1,25 x rho à 20 °C).

Limites usuelles NF C 15-100 pour une installation alimentée par le réseau
public basse tension : 3 % pour l'éclairage, 5 % pour les autres usages.

Ce script est un outil d'aide à la compréhension. Il ne remplace ni la norme
ni l'avis d'un électricien qualifié.
"""
import argparse
import math
import sys

RHO = {"cuivre": 0.0225, "alu": 0.036}
SECTIONS = [1.5, 2.5, 4, 6, 10, 16, 25, 35]
LIMITES = {"eclairage": 3.0, "autre": 5.0}

# Repères NF C 15-100 (tableau 10-1F, circuits courants en logement)
CIRCUITS = [
    ("Éclairage (8 points max)", 1.5, 16),
    ("Prises 16 A (8 max)", 1.5, 16),
    ("Prises 16 A (12 max)", 2.5, 20),
    ("Lave-linge / lave-vaisselle / four", 2.5, 20),
    ("Chauffe-eau", 2.5, 20),
    ("Plaque de cuisson (mono)", 6, 32),
    ("Volets roulants", 1.5, 16),
    ("VMC", 1.5, 2),
]


def fr(x, d=2):
    """Formate un nombre à la française (virgule décimale)."""
    return f"{x:.{d}f}".replace(".", ",")


def courant(puissance_w, tension_v=230.0, cos_phi=1.0, triphase=False):
    if triphase:
        return puissance_w / (math.sqrt(3) * tension_v * cos_phi)
    return puissance_w / (tension_v * cos_phi)


def chute_tension(longueur_m, intensite_a, section_mm2, metal="cuivre",
                  cos_phi=1.0, triphase=False):
    """Chute de tension en volts (longueur = distance aller, pas aller-retour)."""
    k = math.sqrt(3) if triphase else 2.0
    return k * RHO[metal] * longueur_m * intensite_a * cos_phi / section_mm2


def chute_pct(longueur_m, intensite_a, section_mm2, tension_v=230.0, **kw):
    return 100.0 * chute_tension(longueur_m, intensite_a, section_mm2, **kw) / tension_v


def section_mini(longueur_m, intensite_a, limite_pct, tension_v=230.0, **kw):
    """Plus petite section normalisée qui respecte la limite de chute de tension."""
    for s in SECTIONS:
        if chute_pct(longueur_m, intensite_a, s, tension_v, **kw) <= limite_pct:
            return s
    return None


def main(argv=None):
    p = argparse.ArgumentParser(description="Chute de tension et choix de section (NF C 15-100, méthode simplifiée)")
    p.add_argument("-L", "--longueur", type=float, help="longueur du câble en m (distance tableau -> appareil)")
    g = p.add_mutually_exclusive_group()
    g.add_argument("-P", "--puissance", type=float, help="puissance en W")
    g.add_argument("-I", "--intensite", type=float, help="intensité en A")
    p.add_argument("-S", "--section", type=float, help="section en mm² (sinon : proposition)")
    p.add_argument("--usage", choices=LIMITES, default="autre", help="eclairage (3 %%) ou autre (5 %%)")
    p.add_argument("--metal", choices=RHO, default="cuivre")
    p.add_argument("--cosphi", type=float, default=1.0)
    p.add_argument("--tri", action="store_true", help="triphasé 400 V")
    p.add_argument("--tableau", action="store_true", help="affiche les repères NF C 15-100")
    a = p.parse_args(argv)

    if a.tableau:
        print(f"{'Circuit':38} {'Section':>8} {'Disjoncteur':>12}")
        for nom, s, cal in CIRCUITS:
            print(f"{nom:38} {fr(s, 1) + ' mm²':>8} {str(cal) + ' A':>12}")
        return 0

    if a.longueur is None or (a.puissance is None and a.intensite is None):
        p.error("indiquez --longueur et --puissance ou --intensite (ou --tableau)")

    u = 400.0 if a.tri else 230.0
    i = a.intensite if a.intensite is not None else courant(a.puissance, u, a.cosphi, a.tri)
    lim = LIMITES[a.usage]
    kw = dict(metal=a.metal, cos_phi=a.cosphi, triphase=a.tri)

    print(f"Intensité : {fr(i)} A sous {int(u)} V")
    if a.section:
        du = chute_tension(a.longueur, i, a.section, **kw)
        pct = 100 * du / u
        ok = "OK" if pct <= lim else "TROP ÉLEVÉE"
        print(f"Section {fr(a.section, 1)} mm² sur {fr(a.longueur, 0)} m : "
              f"chute {fr(du)} V soit {fr(pct)} % (limite {fr(lim, 0)} %) -> {ok}")
    s = section_mini(a.longueur, i, lim, u, **kw)
    if s is None:
        print("Aucune section jusqu'à 35 mm² ne suffit : revoir le tracé ou la distribution.")
        return 1
    print(f"Section minimale pour la chute de tension : {fr(s, 1)} mm² "
          f"({fr(chute_pct(a.longueur, i, s, u, **kw))} %)")
    print("Rappel : la section doit aussi respecter le calibre du disjoncteur (voir --tableau).")
    return 0


if __name__ == "__main__":
    sys.exit(main())
