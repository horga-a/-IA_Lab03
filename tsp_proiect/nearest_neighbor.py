"""Implementare manuala pentru euristica Nearest Neighbor (TSP)."""

from __future__ import annotations

import time
from math import inf
from typing import List, Tuple


def calculeaza_cost_traseu(matrice: List[List[int]], traseu: List[int]) -> int:
    """Calculeaza costul unui traseu ciclic (ultimul element poate fi start)."""
    if len(traseu) < 2:
        return 0

    cost = 0
    for i in range(len(traseu) - 1):
        cost += matrice[traseu[i]][traseu[i + 1]]
    return cost


def rezolva_tsp_nn(
    n: int,
    matrice: List[List[int]],
    start: int = 0,
) -> Tuple[List[int], int]:
    """Rezolva TSP prin Nearest Neighbor pornind dintr-un oras fix.

    Args:
        n: Numarul de orase.
        matrice: Matricea de distante NxN.
        start: Orasul de start.

    Returns:
        Tuplu `(traseu, cost_total)`.
    """
    if not (0 <= start < n):
        raise ValueError("Start invalid.")

    vizitat = [False] * n
    vizitat[start] = True
    traseu = [start]
    oras_curent = start
    cost_total = 0

    for _ in range(n - 1):
        cel_mai_aproape = -1
        dist_min = inf

        for oras in range(n):
            if not vizitat[oras] and matrice[oras_curent][oras] < dist_min:
                dist_min = matrice[oras_curent][oras]
                cel_mai_aproape = oras

        if cel_mai_aproape == -1:
            break

        traseu.append(cel_mai_aproape)
        vizitat[cel_mai_aproape] = True
        cost_total += int(dist_min)
        oras_curent = cel_mai_aproape

    cost_total += matrice[oras_curent][start]
    traseu.append(start)
    return traseu, cost_total


def rezolva_tsp_nn_multistart(
    n: int,
    matrice: List[List[int]],
) -> Tuple[List[int], int, List[int], List[List[int]]]:
    """Ruleaza Nearest Neighbor din toate oraselor de start.

    Args:
        n: Numarul de orase.
        matrice: Matricea de distante NxN.

    Returns:
        Tuplu `(best_traseu, best_cost, toate_costurile, toate_traseele)`.
    """
    best_traseu: List[int] = []
    best_cost = inf
    toate_costurile: List[int] = []
    toate_traseele: List[List[int]] = []

    for start in range(n):
        traseu, cost = rezolva_tsp_nn(n, matrice, start=start)
        toate_traseele.append(traseu)
        toate_costurile.append(cost)
        if cost < best_cost:
            best_cost = cost
            best_traseu = traseu

    return best_traseu, int(best_cost), toate_costurile, toate_traseele


def rezolva_tsp_nn_timp(
    n: int,
    matrice: List[List[int]],
    timp_max: float,
) -> Tuple[List[int], int, int, float]:
    """Ruleaza NN in bucla pana la expirarea timpului.

    Algoritmul repeta executii NN cu starturi rotative pentru a putea
    imbunatati cea mai buna solutie in intervalul de timp oferit.

    Args:
        n: Numarul de orase.
        matrice: Matricea de distante NxN.
        timp_max: Bugetul de timp in secunde.

    Returns:
        Tuplu `(best_traseu, best_cost, nr_rulari, timp_executie)`.
    """
    if timp_max <= 0:
        raise ValueError("timp_max trebuie sa fie > 0.")

    best_traseu: List[int] = []
    best_cost = inf
    nr_rulari = 0

    t0 = time.perf_counter()
    start_curent = 0

    while (time.perf_counter() - t0) < timp_max:
        traseu, cost = rezolva_tsp_nn(n, matrice, start=start_curent)
        nr_rulari += 1
        if cost < best_cost:
            best_cost = cost
            best_traseu = traseu
        start_curent = (start_curent + 1) % n

    elapsed = time.perf_counter() - t0
    return best_traseu, int(best_cost), nr_rulari, elapsed
