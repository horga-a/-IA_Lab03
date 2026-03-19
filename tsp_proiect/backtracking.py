"""Implementare backtracking pentru TSP cu moduri de oprire configurabile."""

from __future__ import annotations

import time
from math import inf
from typing import List, Tuple


def rezolva_tsp_backtracking(
    n: int,
    matrice: List[List[int]],
    mod: str = "toate",
    timp_max: float | None = None,
    y_max: int | None = None,
    start: int = 0,
) -> Tuple[List[int], float, int, float]:
    """Rezolva TSP prin backtracking cu moduri de oprire.

    Args:
        n: Numarul de orase.
        matrice: Matricea de distante NxN.
        mod: Modul de oprire: `prima`, `toate`, `timp`, `y_solutii`.
        timp_max: Limita de timp in secunde pentru modul `timp`.
        y_max: Numarul maxim de solutii complete pentru modul `y_solutii`.
        start: Orasul de start.

    Returns:
        Tuplu `(traseu_optim, cost_minim, nr_solutii, timp_executie)`.

    Raises:
        ValueError: Daca parametrii de intrare sunt invalizi.
    """
    moduri_permise = {"prima", "toate", "timp", "y_solutii"}
    if mod not in moduri_permise:
        raise ValueError(f"Mod invalid: {mod}. Moduri permise: {sorted(moduri_permise)}")
    if not (0 <= start < n):
        raise ValueError("Start invalid.")
    if mod == "timp" and (timp_max is None or timp_max <= 0):
        raise ValueError("Pentru modul 'timp' trebuie specificat un timp_max > 0.")
    if mod == "y_solutii" and (y_max is None or y_max <= 0):
        raise ValueError("Pentru modul 'y_solutii' trebuie specificat y_max > 0.")

    timp_start = time.perf_counter()
    traseu_optim: List[int] = []
    cost_minim: float = inf
    nr_solutii = 0
    oprire = False

    vizitat = [False] * n
    vizitat[start] = True
    traseu_curent = [start]

    def trebuie_oprit() -> bool:
        if mod != "timp":
            return False
        assert timp_max is not None
        return (time.perf_counter() - timp_start) >= timp_max

    def backtrack(oras_curent: int, cost_curent: float) -> None:
        nonlocal traseu_optim, cost_minim, nr_solutii, oprire

        if oprire:
            return
        if trebuie_oprit():
            oprire = True
            return

        if len(traseu_curent) == n:
            cost_total = cost_curent + matrice[oras_curent][start]
            nr_solutii += 1

            if cost_total < cost_minim:
                cost_minim = cost_total
                traseu_optim = traseu_curent.copy()

            if mod == "prima":
                oprire = True
            elif mod == "y_solutii":
                assert y_max is not None
                if nr_solutii >= y_max:
                    oprire = True
            return

        for urmator in range(n):
            if oprire:
                return
            if vizitat[urmator]:
                continue

            cost_nou = cost_curent + matrice[oras_curent][urmator]
            if cost_nou >= cost_minim:
                continue

            vizitat[urmator] = True
            traseu_curent.append(urmator)
            backtrack(urmator, cost_nou)
            traseu_curent.pop()
            vizitat[urmator] = False

    backtrack(start, 0)

    timp_executie = time.perf_counter() - timp_start
    if traseu_optim:
        traseu_optim = traseu_optim + [start]

    return traseu_optim, cost_minim, nr_solutii, timp_executie
