"""Punct de intrare CLI pentru proiectul TSP."""

from __future__ import annotations

import argparse
import sys

from backtracking import rezolva_tsp_backtracking
from io_utils import citeste_matrice, formateaza_traseu, genereaza_matrice_aleatorie
from nearest_neighbor import rezolva_tsp_nn, rezolva_tsp_nn_multistart, rezolva_tsp_nn_timp
from performance import (
    calculeaza_date_calitate_timp_fix,
    calculeaza_date_gap,
    genereaza_grafic_calitate,
    genereaza_grafic_gap,
    ruleaza_experiment,
)


def construieste_parser() -> argparse.ArgumentParser:
    """Construieste parser-ul pentru argumentele din linia de comanda."""
    parser = argparse.ArgumentParser(description="Rezolvare TSP: BT / NN / NN AIMA")
    parser.add_argument(
        "fisier",
        nargs="?",
        help="Fisier de intrare cu matricea distantelor. Optional daca se foloseste --random-n.",
    )
    parser.add_argument(
        "--algoritm",
        choices=["bt", "nn", "nn_aima", "perf"],
        default="bt",
        help="Algoritmul folosit.",
    )
    parser.add_argument(
        "--mod",
        choices=["prima", "toate", "timp", "y_solutii"],
        default="toate",
        help="Mod de oprire/rulare.",
    )
    parser.add_argument("--timp", type=float, default=60.0, help="Limita de timp in secunde.")
    parser.add_argument("--y", type=int, default=10, help="Numarul Y de solutii pentru modul y_solutii.")
    parser.add_argument("--start", type=int, default=0, help="Orasul de start pentru rulare simpla.")
    parser.add_argument("--random-n", type=int, default=None, help="Genereaza instanta random cu N orase.")
    parser.add_argument("--seed", type=int, default=42, help="Seed pentru instanta random.")
    parser.add_argument(
        "--grafice-extra",
        action="store_true",
        help="In modul perf, genereaza si graficele suplimentare (calitate + gap).",
    )
    return parser


def incarca_instanta(args: argparse.Namespace):
    """Incarca instanta TSP din fisier sau o genereaza aleator."""
    if args.random_n is not None:
        n = args.random_n
        matrice = genereaza_matrice_aleatorie(n, seed=args.seed)
        return n, matrice

    if not args.fisier:
        raise ValueError("Trebuie sa specificati un fisier de intrare sau --random-n.")

    return citeste_matrice(args.fisier)


def afiseaza_rezultat(
    n: int,
    traseu,
    cost,
    nr_solutii=None,
    timp_exec=None,
) -> None:
    """Afiseaza rezultatul final intr-un format consistent."""
    print(f"N:              {n}")
    print(f"Traseu gasit:   {formateaza_traseu(traseu) if traseu else '-'}")
    print(f"Cost minim:     {cost}")
    if nr_solutii is not None:
        print(f"Solutii gasite: {nr_solutii}")
    if timp_exec is not None:
        print(f"Timp executie:  {timp_exec:.6f} sec")


def ruleaza_bt(args: argparse.Namespace, n: int, matrice):
    """Ruleaza modul backtracking."""
    extra = {}
    if args.mod == "timp":
        extra["timp_max"] = args.timp
    if args.mod == "y_solutii":
        extra["y_max"] = args.y

    traseu, cost, nr_solutii, timp_exec = rezolva_tsp_backtracking(
        n,
        matrice,
        mod=args.mod,
        start=args.start,
        **extra,
    )
    afiseaza_rezultat(n, traseu, cost, nr_solutii=nr_solutii, timp_exec=timp_exec)


def ruleaza_nn(args: argparse.Namespace, n: int, matrice):
    """Ruleaza implementarea manuala NN."""
    if args.mod == "prima":
        traseu, cost = rezolva_tsp_nn(n, matrice, start=args.start)
        afiseaza_rezultat(n, traseu, cost)
        return

    if args.mod == "y_solutii":
        traseu, cost, costuri, trasee = rezolva_tsp_nn_multistart(n, matrice)
        for idx, c in enumerate(costuri):
            print(f"Start {idx}: {formateaza_traseu(trasee[idx])}  (cost={c})")
        afiseaza_rezultat(n, traseu, cost, nr_solutii=len(costuri))
        return

    if args.mod == "timp":
        traseu, cost, nr_rulari, elapsed = rezolva_tsp_nn_timp(n, matrice, timp_max=args.timp)
        afiseaza_rezultat(n, traseu, cost, nr_solutii=nr_rulari, timp_exec=elapsed)
        return

    raise ValueError("Modul 'toate' nu este aplicabil pentru NN greedy.")


def ruleaza_nn_aima(args: argparse.Namespace, n: int, matrice):
    """Ruleaza implementarea NN din aima3."""
    from nn_aima import rezolva_tsp_nn_aima, rezolva_tsp_nn_aima_multistart

    if args.mod == "prima":
        traseu, cost = rezolva_tsp_nn_aima(n, matrice, start=args.start)
        afiseaza_rezultat(n, traseu, cost)
        return

    if args.mod == "y_solutii":
        traseu, cost, costuri, trasee = rezolva_tsp_nn_aima_multistart(n, matrice)
        for idx, c in enumerate(costuri):
            print(f"Start {idx}: {formateaza_traseu(trasee[idx])}  (cost={c})")
        afiseaza_rezultat(n, traseu, cost, nr_solutii=len(costuri))
        return

    raise ValueError("Pentru nn_aima sunt suportate modurile 'prima' si 'y_solutii'.")


def ruleaza_perf(args: argparse.Namespace) -> None:
    """Ruleaza experimentele de performanta si genereaza grafice."""
    date = ruleaza_experiment()
    print("Grafic salvat: comparare_performanta.png")

    if args.grafice_extra:
        date_calitate = calculeaza_date_calitate_timp_fix(n=15, minute=[1, 2, 5], seed=args.seed)
        genereaza_grafic_calitate(date_calitate)
        print("Grafic salvat: calitate_timp_fix.png")

        date_gap = calculeaza_date_gap(valori_n=[5, 7, 8, 10, 12], seed=args.seed)
        genereaza_grafic_gap(date_gap)
        print("Grafic salvat: gap_fata_optim.png")

    print("Dimensiuni BT testate:", date["valori_n_bt"])
    print("Dimensiuni NN testate:", date["valori_n_nn"])


def main() -> int:
    """Punctul principal de executie."""
    parser = construieste_parser()
    args = parser.parse_args()

    try:
        if args.algoritm == "perf":
            ruleaza_perf(args)
            return 0

        n, matrice = incarca_instanta(args)

        if args.algoritm == "bt":
            ruleaza_bt(args, n, matrice)
        elif args.algoritm == "nn":
            ruleaza_nn(args, n, matrice)
        elif args.algoritm == "nn_aima":
            ruleaza_nn_aima(args, n, matrice)
        else:
            raise ValueError("Algoritm necunoscut.")

        return 0
    except Exception as exc:
        print(f"Eroare: {exc}", file=sys.stderr)
        return 1


if __name__ == "__main__":
    raise SystemExit(main())
