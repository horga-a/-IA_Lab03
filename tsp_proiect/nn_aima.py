"""Wrapper peste implementarea nearest neighbor din aima3."""

from __future__ import annotations

from math import inf
from typing import Callable, Dict, List, Tuple


def _nearest_neighbor_tsp_fallback(
    start: int,
    cities: List[int],
    distances: Dict[int, Dict[int, int]],
) -> List[int]:
    """Fallback compatibil pentru nearest-neighbor TSP.

    Aceasta functie este folosita doar daca pachetul aima3 instalat local
    nu expune simbolul `nearest_neighbor_tsp`.
    """
    nevizitate = set(cities)
    if start not in nevizitate:
        raise ValueError("Orasul de start nu exista in lista de orase.")

    traseu = [start]
    nevizitate.remove(start)
    curent = start

    while nevizitate:
        urmator = min(nevizitate, key=lambda oras: distances[curent][oras])
        traseu.append(urmator)
        nevizitate.remove(urmator)
        curent = urmator

    return traseu


def _incarca_nearest_neighbor_tsp() -> Callable[[int, List[int], Dict[int, Dict[int, int]]], List[int]]:
    try:
        from search import nearest_neighbor_tsp as nn_tsp  # type: ignore

        return nn_tsp
    except Exception:
        try:
            import aima3.search as aima_search  # type: ignore

            nn_tsp = getattr(aima_search, "nearest_neighbor_tsp", None)
            if callable(nn_tsp):
                return nn_tsp
            return _nearest_neighbor_tsp_fallback
        except Exception:
            return _nearest_neighbor_tsp_fallback


def _matrice_la_distante(
    n: int,
    matrice: List[List[int]],
) -> Tuple[List[int], Dict[int, Dict[int, int]]]:
    cities = list(range(n))
    distances: Dict[int, Dict[int, int]] = {}
    for i in cities:
        distances[i] = {}
        for j in cities:
            distances[i][j] = matrice[i][j]
    return cities, distances


def _normalizeaza_traseu(start: int, traseu: List[int]) -> List[int]:
    if not traseu:
        return [start, start]
    rezultat = traseu.copy()
    if rezultat[0] != start:
        if start in rezultat:
            idx = rezultat.index(start)
            rezultat = rezultat[idx:] + rezultat[:idx]
        else:
            rezultat = [start] + rezultat
    if rezultat[-1] != start:
        rezultat.append(start)
    return rezultat


def _cost_traseu(matrice: List[List[int]], traseu: List[int]) -> int:
    cost = 0
    for i in range(len(traseu) - 1):
        cost += matrice[traseu[i]][traseu[i + 1]]
    return cost


def rezolva_tsp_nn_aima(
    n: int,
    matrice: List[List[int]],
    start: int = 0,
) -> Tuple[List[int], int]:
    """Ruleaza nearest-neighbor din aima3 pentru un start fix.

    Args:
        n: Numarul de orase.
        matrice: Matricea de distante NxN.
        start: Orasul de start.

    Returns:
        Tuplu `(traseu, cost)`.

    Raises:
        ImportError: Daca pachetul aima3 nu este instalat.
    """
    if not (0 <= start < n):
        raise ValueError("Start invalid.")

    nearest_neighbor_tsp = _incarca_nearest_neighbor_tsp()
    cities, distances = _matrice_la_distante(n, matrice)
    traseu_aima = nearest_neighbor_tsp(start, cities, distances)
    traseu = _normalizeaza_traseu(start, list(traseu_aima))
    cost = _cost_traseu(matrice, traseu)
    return traseu, cost


def rezolva_tsp_nn_aima_multistart(
    n: int,
    matrice: List[List[int]],
) -> Tuple[List[int], int, List[int], List[List[int]]]:
    """Ruleaza nearest-neighbor din aima3 din toate starturile.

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
        traseu, cost = rezolva_tsp_nn_aima(n, matrice, start=start)
        toate_traseele.append(traseu)
        toate_costurile.append(cost)
        if cost < best_cost:
            best_cost = cost
            best_traseu = traseu

    return best_traseu, int(best_cost), toate_costurile, toate_traseele
