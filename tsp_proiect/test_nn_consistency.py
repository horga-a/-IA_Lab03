"""Automated consistency checks for manual NN and nn_aima wrappers."""

from __future__ import annotations

import argparse
from typing import List, Tuple

from io_utils import citeste_matrice, genereaza_matrice_aleatorie
from nearest_neighbor import rezolva_tsp_nn, rezolva_tsp_nn_multistart
from nn_aima import rezolva_tsp_nn_aima, rezolva_tsp_nn_aima_multistart


def _check_single_start(n: int, matrice: List[List[int]]) -> List[str]:
    erori: List[str] = []
    for start in range(n):
        traseu_manual, cost_manual = rezolva_tsp_nn(n, matrice, start=start)
        traseu_aima, cost_aima = rezolva_tsp_nn_aima(n, matrice, start=start)
        if cost_manual != cost_aima:
            erori.append(
                f"single_start n={n} start={start}: cost manual={cost_manual}, aima={cost_aima}"
            )
        if traseu_manual != traseu_aima:
            erori.append(
                "single_start "
                f"n={n} start={start}: traseu manual={traseu_manual}, aima={traseu_aima}"
            )
    return erori


def _check_multistart(n: int, matrice: List[List[int]]) -> List[str]:
    erori: List[str] = []

    best_m, cost_m, costs_m, tours_m = rezolva_tsp_nn_multistart(n, matrice)
    best_a, cost_a, costs_a, tours_a = rezolva_tsp_nn_aima_multistart(n, matrice)

    if cost_m != cost_a:
        erori.append(f"multistart n={n}: best cost manual={cost_m}, aima={cost_a}")
    if best_m != best_a:
        erori.append(f"multistart n={n}: best route manual={best_m}, aima={best_a}")
    if costs_m != costs_a:
        erori.append(f"multistart n={n}: all costs manual={costs_m}, aima={costs_a}")
    if tours_m != tours_a:
        erori.append(f"multistart n={n}: all routes manual={tours_m}, aima={tours_a}")

    return erori


def ruleaza_teste(
    random_cases: int,
    min_n: int,
    max_n: int,
    seed: int,
) -> Tuple[int, int, List[str]]:
    """Run consistency tests between manual NN and nn_aima.

    Args:
        random_cases: Number of random instances to test.
        min_n: Minimum instance size.
        max_n: Maximum instance size.
        seed: Base seed for reproducibility.

    Returns:
        Tuple `(total_tests, failed_tests, errors)`.
    """
    total = 0
    failed = 0
    erori: List[str] = []

    for fisier in ("orase.txt", "orase5.txt"):
        try:
            n, matrice = citeste_matrice(fisier)
        except Exception as exc:
            erori.append(f"Nu pot citi {fisier}: {exc}")
            failed += 1
            total += 1
            continue

        total += 1
        e = _check_single_start(n, matrice) + _check_multistart(n, matrice)
        if e:
            failed += 1
            erori.extend([f"[{fisier}] {x}" for x in e])

    n_span = max(1, max_n - min_n + 1)
    for idx in range(random_cases):
        n = min_n + (idx % n_span)
        matrice = genereaza_matrice_aleatorie(n=n, seed=seed + idx)

        total += 1
        e = _check_single_start(n, matrice) + _check_multistart(n, matrice)
        if e:
            failed += 1
            erori.extend([f"[random #{idx + 1}, n={n}] {x}" for x in e])

    return total, failed, erori


def main() -> int:
    """CLI entrypoint for automated consistency checks."""
    parser = argparse.ArgumentParser(description="Test consistency: NN manual vs nn_aima")
    parser.add_argument("--random-cases", type=int, default=30, help="Number of random instances.")
    parser.add_argument("--min-n", type=int, default=4, help="Minimum N.")
    parser.add_argument("--max-n", type=int, default=10, help="Maximum N.")
    parser.add_argument("--seed", type=int, default=42, help="Random seed base.")
    args = parser.parse_args()

    total, failed, errors = ruleaza_teste(
        random_cases=args.random_cases,
        min_n=args.min_n,
        max_n=args.max_n,
        seed=args.seed,
    )

    print("=== NN Consistency Test ===")
    print(f"Total suites: {total}")
    print(f"Failed suites: {failed}")

    if errors:
        print("\nDetalii erori:")
        for err in errors[:50]:
            print(f"- {err}")
        if len(errors) > 50:
            print(f"... (+{len(errors) - 50} erori suplimentare)")
        return 1

    print("Rezultat: PASS")
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
