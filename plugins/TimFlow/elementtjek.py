# -*- coding: utf-8 -*-
"""Tjek af modelelementer før beregning.

TimFlow opstiller ligninger i kontrolpunkter midt på hvert segment af hvert
element (RiverString). Hvis to elementer har et fælles segment, eller et
element har et segment med længden 0, bliver ligningssystemet singulært, og
beregningen stopper med "numpy.linalg.LinAlgError: Singular matrix".

Modulet bruger kun Python-standardbiblioteket, så det kan testes uden QGIS.
"""

TOLERANCE = 0.01  # m - punkter tættere på hinanden end dette regnes som ens


def _noegle(x, y):
    return (round(x / TOLERANCE), round(y / TOLERANCE))


def find_problemer(elementer):
    """elementer: liste af (navn, [(x, y), ...]) i den rækkefølge, de bruges.

    Returnerer en liste af fejltekster. Tom liste betyder, at alt er i orden.
    """
    fejl = []

    # 1) Segmenter med længden 0 (to ens punkter efter hinanden)
    for navn, coords in elementer:
        steder = [coords[i] for i in range(len(coords) - 1)
                  if _noegle(*coords[i]) == _noegle(*coords[i + 1])]
        if len(steder) == 1:
            x, y = steder[0]
            fejl.append(
                f"Laget '{navn}' har to punkter efter hinanden på samme sted "
                f"(ca. {x:.2f}, {y:.2f}). Slet det ene punkt."
            )
        elif steder:
            liste = "; ".join(f"({x:.2f}, {y:.2f})" for x, y in steder)
            fejl.append(
                f"Laget '{navn}' har {len(steder)} steder, hvor to punkter ligger "
                f"efter hinanden på samme sted: {liste}. Slet det ene punkt hvert sted."
            )

    # 2) Segmenter, der går igen i flere elementer (eller to gange i samme)
    ejere = {}  # segment -> liste af elementnavne
    for navn, coords in elementer:
        for i in range(len(coords) - 1):
            a, b = _noegle(*coords[i]), _noegle(*coords[i + 1])
            if a == b:
                continue
            seg = (a, b) if a <= b else (b, a)
            ejere.setdefault(seg, []).append(navn)

    par = {}  # (navn1, navn2) -> antal fælles segmenter
    for navne in ejere.values():
        if len(navne) < 2:
            continue
        unikke = sorted(set(navne))
        if len(unikke) == 1:
            par[(unikke[0], unikke[0])] = par.get((unikke[0], unikke[0]), 0) + 1
            continue
        for i in range(len(unikke)):
            for j in range(i + 1, len(unikke)):
                k = (unikke[i], unikke[j])
                par[k] = par.get(k, 0) + 1

    antal_seg = {navn: max(len(c) - 1, 0) for navn, c in elementer}
    for (n1, n2), n in sorted(par.items()):
        if n1 == n2:
            fejl.append(
                f"Laget '{n1}' går over det samme stykke {n} gang(e) mere end én gang. "
                f"Ret punkternes placering eller rækkefølge."
            )
        elif n == antal_seg.get(n1) == antal_seg.get(n2):
            fejl.append(
                f"Lagene '{n1}' og '{n2}' har præcis samme geometri. "
                f"Slet det ene lag, eller ret dets punkter."
            )
        else:
            fejl.append(
                f"Lagene '{n1}' og '{n2}' ligger oven i hinanden på {n} stykke(r). "
                f"Flyt punkterne, så de to elementer ikke deler samme strækning."
            )
    return fejl
