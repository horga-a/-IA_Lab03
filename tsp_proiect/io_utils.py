"""Functii de intrare/iesire pentru instante TSP."""

from __future__ import annotations

import random
from typing import List, Tuple


def citeste_matrice(cale: str) -> Tuple[int, List[List[int]]]:
    """Citeste o matrice de distante din fisier text.

    Args:
        cale: Calea catre fisierul de intrare.

    Returns:
        Un tuplu `(n, matrice)` unde `n` este numarul de orase.

    Raises:
        ValueError: Daca formatul fisierului este invalid.
        FileNotFoundError: Daca fisierul nu exista.
    """
    with open(cale, "r", encoding="utf-8") as fisier:
        linii = [linie.strip() for linie in fisier.readlines() if linie.strip()]

    if not linii:
        raise ValueError("Fisierul este gol.")

    try:
        n = int(linii[0])
    except ValueError as exc:
        raise ValueError("Prima linie trebuie sa contina un numar intreg N.") from exc

    if n <= 1:
        raise ValueError("N trebuie sa fie cel putin 2.")

    if len(linii) - 1 != n:
        raise ValueError("Numarul de linii pentru matrice nu corespunde cu N.")

    matrice: List[List[int]] = []
    for idx, linie in enumerate(linii[1:], start=1):
        valori = linie.split()
        if len(valori) != n:
            raise ValueError(
                f"Linia {idx + 1} trebuie sa contina exact {n} valori, "
                f"dar are {len(valori)}."
            )
        try:
            rand = [int(x) for x in valori]
        except ValueError as exc:
            raise ValueError(
                f"Linia {idx + 1} contine valori neintregi."
            ) from exc
        matrice.append(rand)

    for i in range(n):
        if matrice[i][i] != 0:
            raise ValueError("Elementele de pe diagonala principala trebuie sa fie 0.")
        for j in range(n):
            if i != j and matrice[i][j] <= 0:
                raise ValueError("Distantele intre orase distincte trebuie sa fie pozitive.")
            if matrice[i][j] != matrice[j][i]:
                raise ValueError("Matricea trebuie sa fie simetrica.")

    return n, matrice


def genereaza_matrice_aleatorie(
    n: int,
    seed: int | None = None,
    dist_min: int = 1,
    dist_max: int = 100,
) -> List[List[int]]:
    """Genereaza o matrice de distante NxN simetrica.

    Args:
        n: Numarul de orase.
        seed: Seed optional pentru reproductibilitate.
        dist_min: Distanta minima intre doua orase diferite.
        dist_max: Distanta maxima intre doua orase diferite.

    Returns:
        Matricea de distante simetrica.

    Raises:
        ValueError: Daca intervalul distantelor este invalid.
    """
    if n <= 1:
        raise ValueError("n trebuie sa fie cel putin 2.")
    if dist_min <= 0 or dist_max < dist_min:
        raise ValueError("Intervalul distantelor este invalid.")

    generator = random.Random(seed)
    matrice = [[0 for _ in range(n)] for _ in range(n)]

    for i in range(n):
        for j in range(i + 1, n):
            d = generator.randint(dist_min, dist_max)
            matrice[i][j] = d
            matrice[j][i] = d

    return matrice


def formateaza_traseu(traseu: List[int]) -> str:
    """Formateaza traseul pentru afisare."""
    return " -> ".join(str(x) for x in traseu)
