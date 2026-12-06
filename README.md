# chute-tension

Petit outil Python (sans dépendance) pour **calculer la chute de tension d'un circuit électrique domestique** et vérifier qu'une section de câble convient, selon la méthode simplifiée utilisée avec la norme NF C 15-100.

> Outil pédagogique : il aide à comprendre pourquoi un long circuit demande parfois une section plus grosse. Il ne remplace ni la norme, ni un diagnostic sur place par un électricien qualifié.

## Pourquoi la chute de tension compte

Plus un câble est long et fin, plus il perd de tension. Une chute trop forte se traduit par des lampes qui faiblissent, des moteurs qui peinent, des appareils qui chauffent. Pour une installation alimentée par le réseau public basse tension, la NF C 15-100 retient en pratique :

| Usage | Chute de tension maximale |
|---|---|
| Éclairage | 3 % |
| Autres usages | 5 % |

## Formule

```
monophasé : ΔU = 2 × ρ × L × I × cos φ / S
triphasé  : ΔU = √3 × ρ × L × I × cos φ / S
```

- `ρ` = 0,0225 Ω·mm²/m pour le cuivre (résistivité en service), 0,036 pour l'aluminium
- `L` = longueur du câble en mètres (distance tableau → appareil)
- `I` = intensité en ampères, `S` = section en mm²

## Utilisation

```bash
# Repères NF C 15-100 (section / calibre du disjoncteur)
python3 chute_tension.py --tableau

# Plaque de cuisson 7 000 W, 30 m de câble en 6 mm²
python3 chute_tension.py -L 30 -P 7000 -S 6
# Intensité : 30,43 A sous 230 V
# Section 6,0 mm² sur 30 m : chute 6,85 V soit 2,98 % (limite 5 %) -> OK

# Circuit d'éclairage 10 A sur 25 m en 1,5 mm²
python3 chute_tension.py -L 25 -I 10 --usage eclairage -S 1.5
# ... soit 3,26 % (limite 3 %) -> TROP ÉLEVÉE
# Section minimale pour la chute de tension : 2,5 mm² (1,96 %)
```

En Python :

```python
from chute_tension import chute_pct, section_mini
chute_pct(30, 30.4, 6)          # ≈ 2,97 %
section_mini(25, 10, 3.0)       # 2.5
```

## Les deux règles à respecter ensemble

1. **Le calibre du disjoncteur** impose une section minimale (par exemple 1,5 mm² en 16 A, 2,5 mm² en 20 A, 6 mm² en 32 A pour une plaque de cuisson).
2. **La chute de tension** peut imposer une section *plus grosse* quand le circuit est long.

L'outil vérifie le point 2 et rappelle le point 1 avec `--tableau`. La section retenue est la plus grande des deux.

## Et sur une vraie installation ?

Une installation de plus de 20 ans, des prises sans terre ou un disjoncteur qui saute souvent sont des signes qu'un diagnostic s'impose avant de toucher aux sections. Pour un exemple de démarche complète (diagnostic, devis, mise aux normes NF C 15-100), voir ce guide sur la [rénovation électrique](https://lesbonselectriciens.fr/renovation-electrique/) par un électricien de la région de Montpellier.

## Licence

MIT
