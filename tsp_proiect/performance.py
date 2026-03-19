"""Experimente de performanta pentru TSP (BT vs NN)."""

from __future__ import annotations

import time
from typing import Any, Dict, List

from backtracking import rezolva_tsp_backtracking
from io_utils import genereaza_matrice_aleatorie as _genereaza_matrice_aleatorie
from nearest_neighbor import rezolva_tsp_nn, rezolva_tsp_nn_multistart, rezolva_tsp_nn_timp

try:
    from nn_aima import rezolva_tsp_nn_aima, rezolva_tsp_nn_aima_multistart

    AIMA_DISPONIBIL = True
except Exception:
    AIMA_DISPONIBIL = False


def genereaza_matrice_aleatorie(n: int, seed: int | None = None) -> List[List[int]]:
    """Genereaza o matrice de distante NxN simetrica cu valori in [1, 100].

    Args:
        n: Numarul de orase.
        seed: Seed optional pentru reproductibilitate.

    Returns:
        Matricea de distante.
    """
    return _genereaza_matrice_aleatorie(n=n, seed=seed, dist_min=1, dist_max=100)


def masoara_timp_bt(n: int, matrice: List[List[int]], mod: str, **kwargs: Any) -> Dict[str, Any]:
    """Masoara timpul de executie pentru backtracking pe o instanta data.

    Args:
        n: Numarul de orase.
        matrice: Matricea de distante.
        mod: Modul de rulare pentru BT.
        **kwargs: Parametri suplimentari (`timp_max`, `y_max`, `start`).

    Returns:
        Dictionar cu metrici: `time`, `cost`, `solutions`, `route`.
    """
    t0 = time.perf_counter()
    traseu, cost, nr_solutii, _ = rezolva_tsp_backtracking(n, matrice, mod=mod, **kwargs)
    elapsed = time.perf_counter() - t0
    return {
        "time": elapsed,
        "cost": cost,
        "solutions": nr_solutii,
        "route": traseu,
    }


def masoara_timp_nn(
    n: int,
    matrice: List[List[int]],
    multistart: bool = False,
    foloseste_aima: bool = False,
) -> Dict[str, Any]:
    """Masoara timpul de executie pentru NN pe o instanta data.

    Args:
        n: Numarul de orase.
        matrice: Matricea de distante.
        multistart: Daca se ruleaza varianta multistart.
        foloseste_aima: Daca se foloseste implementarea aima3.

    Returns:
        Dictionar cu metrici: `time`, `cost`, `route`.
    """
    t0 = time.perf_counter()

    if foloseste_aima:
        if not AIMA_DISPONIBIL:
            raise ImportError("aima3 nu este instalat.")
        if multistart:
            traseu, cost, _, _ = rezolva_tsp_nn_aima_multistart(n, matrice)
        else:
            traseu, cost = rezolva_tsp_nn_aima(n, matrice, start=0)
    else:
        if multistart:
            traseu, cost, _, _ = rezolva_tsp_nn_multistart(n, matrice)
        else:
            traseu, cost = rezolva_tsp_nn(n, matrice, start=0)

    elapsed = time.perf_counter() - t0
    return {
        "time": elapsed,
        "cost": cost,
        "route": traseu,
    }


def ruleaza_experiment() -> Dict[str, Any]:
    """Ruleaza experimentul principal: timpi de executie pentru mai multe N.

    Returns:
        Datele experimentului, folosite si pentru generarea graficelor.
    """
    import random

    valori_n_bt = [5, 8, 10, 12]
    valori_n_nn = [5, 8, 10, 12, 15, 20, 30, 50]

    random.seed(42)

    date: Dict[str, Any] = {
        "valori_n_bt": valori_n_bt,
        "valori_n_nn": valori_n_nn,
        "bt_prima": [],
        "bt_y_solutii": [],
        "nn_prima": [],
        "nn_multistart": [],
        "nn_aima_prima": [],
        "nn_aima_multistart": [],
    }

    for n in valori_n_nn:
        matrice = genereaza_matrice_aleatorie(n, seed=42 + n)

        rez_nn_prima = masoara_timp_nn(n, matrice, multistart=False, foloseste_aima=False)
        rez_nn_multi = masoara_timp_nn(n, matrice, multistart=True, foloseste_aima=False)
        date["nn_prima"].append(rez_nn_prima["time"])
        date["nn_multistart"].append(rez_nn_multi["time"])

        if AIMA_DISPONIBIL:
            rez_aima_prima = masoara_timp_nn(n, matrice, multistart=False, foloseste_aima=True)
            rez_aima_multi = masoara_timp_nn(n, matrice, multistart=True, foloseste_aima=True)
            date["nn_aima_prima"].append(rez_aima_prima["time"])
            date["nn_aima_multistart"].append(rez_aima_multi["time"])

        if n in valori_n_bt:
            rez_bt_prima = masoara_timp_bt(n, matrice, mod="prima")
            rez_bt_y = masoara_timp_bt(n, matrice, mod="y_solutii", y_max=n)
            date["bt_prima"].append(rez_bt_prima["time"])
            date["bt_y_solutii"].append(rez_bt_y["time"])

    genereaza_grafic_timpi(date)
    return date


def genereaza_grafic_timpi(date: Dict[str, Any]) -> None:
    """Genereaza graficul 1 (timpi de rulare) si il salveaza ca PNG.

    Args:
        date: Datele rezultate din experiment.
    """
    import matplotlib.pyplot as plt

    valori_n_bt = date["valori_n_bt"]
    valori_n_nn = date["valori_n_nn"]

    fig, axe = plt.subplots(1, 2, figsize=(14, 5))

    axe[0].plot(valori_n_bt, date["bt_prima"], marker="o", label="BT prima")
    axe[0].plot(valori_n_bt, date["bt_y_solutii"], marker="o", label="BT y_solutii (Y=N)")
    axe[0].plot(valori_n_nn, date["nn_prima"], marker="o", label="NN prima")
    axe[0].plot(valori_n_nn, date["nn_multistart"], marker="o", label="NN multistart")

    if date["nn_aima_prima"]:
        axe[0].plot(valori_n_nn, date["nn_aima_prima"], marker="x", label="NN AIMA prima")
    if date["nn_aima_multistart"]:
        axe[0].plot(
            valori_n_nn,
            date["nn_aima_multistart"],
            marker="x",
            label="NN AIMA multistart",
        )

    axe[0].set_title("Comparare timpi (scala liniara)")
    axe[0].set_xlabel("N")
    axe[0].set_ylabel("Timp (sec)")
    axe[0].grid(True, alpha=0.3)
    axe[0].legend()

    axe[1].plot(valori_n_bt, date["bt_prima"], marker="o", label="BT prima")
    axe[1].plot(valori_n_bt, date["bt_y_solutii"], marker="o", label="BT y_solutii (Y=N)")
    axe[1].plot(valori_n_nn, date["nn_prima"], marker="o", label="NN prima")
    axe[1].plot(valori_n_nn, date["nn_multistart"], marker="o", label="NN multistart")

    if date["nn_aima_prima"]:
        axe[1].plot(valori_n_nn, date["nn_aima_prima"], marker="x", label="NN AIMA prima")
    if date["nn_aima_multistart"]:
        axe[1].plot(
            valori_n_nn,
            date["nn_aima_multistart"],
            marker="x",
            label="NN AIMA multistart",
        )

    axe[1].set_title("Comparare timpi (scala logaritmica)")
    axe[1].set_xlabel("N")
    axe[1].set_ylabel("Timp (sec)")
    axe[1].set_yscale("log")
    axe[1].grid(True, alpha=0.3)
    axe[1].legend()

    fig.tight_layout()
    fig.savefig("comparare_performanta.png", dpi=150)
    plt.close(fig)


def genereaza_grafic_calitate(date: Dict[str, Any]) -> None:
    """Genereaza graficul 2 (calitate la timp fix) si il salveaza ca PNG.

    Args:
        date: Dictionar cu cheile `minute`, `bt_costuri`, `nn_costuri`.
    """
    import matplotlib.pyplot as plt

    minute = date["minute"]
    bt_costuri = date["bt_costuri"]
    nn_costuri = date["nn_costuri"]

    x = list(range(len(minute)))
    latime = 0.35

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.bar([v - latime / 2 for v in x], bt_costuri, width=latime, label="BT timp")
    ax.bar([v + latime / 2 for v in x], nn_costuri, width=latime, label="NN timp")

    ax.set_xticks(x)
    ax.set_xticklabels([str(m) for m in minute])
    ax.set_xlabel("Timp (minute)")
    ax.set_ylabel("Cost solutie")
    ax.set_title("Calitate solutie la timp fix")
    ax.grid(True, axis="y", alpha=0.3)
    ax.legend()

    fig.tight_layout()
    fig.savefig("calitate_timp_fix.png", dpi=150)
    plt.close(fig)


def genereaza_grafic_gap(date: Dict[str, Any]) -> None:
    """Genereaza graficul 3 (gap% fata de optim) si il salveaza ca PNG.

    Args:
        date: Dictionar cu cheile `n` si `gap_percent`.
    """
    import matplotlib.pyplot as plt

    valori_n = date["n"]
    gap = date["gap_percent"]

    fig, ax = plt.subplots(figsize=(8, 5))
    ax.plot(valori_n, gap, marker="o")
    ax.set_xlabel("N")
    ax.set_ylabel("Gap (%)")
    ax.set_title("Gap NN multistart fata de optim BT")
    ax.grid(True, alpha=0.3)

    fig.tight_layout()
    fig.savefig("gap_fata_optim.png", dpi=150)
    plt.close(fig)


def calculeaza_date_calitate_timp_fix(
    n: int,
    minute: List[int],
    seed: int = 42,
) -> Dict[str, Any]:
    """Calculeaza datele pentru graficul de calitate la timp fix.

    Args:
        n: Dimensiunea instantei TSP.
        minute: Lista de bugete de timp in minute.
        seed: Seed pentru instanta.

    Returns:
        Dictionar pregatit pentru `genereaza_grafic_calitate`.
    """
    matrice = genereaza_matrice_aleatorie(n, seed=seed)

    bt_costuri: List[float] = []
    nn_costuri: List[float] = []

    for m in minute:
        timp_sec = float(m * 60)
        _, cost_bt, _, _ = rezolva_tsp_backtracking(n, matrice, mod="timp", timp_max=timp_sec)
        _, cost_nn, _, _ = rezolva_tsp_nn_timp(n, matrice, timp_max=timp_sec)
        bt_costuri.append(cost_bt)
        nn_costuri.append(cost_nn)

    return {
        "minute": minute,
        "bt_costuri": bt_costuri,
        "nn_costuri": nn_costuri,
    }


def calculeaza_date_gap(
    valori_n: List[int] | None = None,
    seed: int = 42,
) -> Dict[str, Any]:
    """Calculeaza datele pentru graficul de gap fata de optim.

    Args:
        valori_n: Valorile N pentru care se calculeaza gap-ul.
        seed: Seed de baza pentru instante.

    Returns:
        Dictionar pregatit pentru `genereaza_grafic_gap`.
    """
    if valori_n is None:
        valori_n = [5, 7, 8, 10, 12]

    gap_percent: List[float] = []

    for n in valori_n:
        matrice = genereaza_matrice_aleatorie(n, seed=seed + n)
        _, cost_bt, _, _ = rezolva_tsp_backtracking(n, matrice, mod="toate")
        _, cost_nn, _, _ = rezolva_tsp_nn_multistart(n, matrice)

        if cost_bt == 0 or cost_bt == float("inf"):
            gap = 0.0
        else:
            gap = float((cost_nn - cost_bt) / cost_bt * 100.0)
        gap_percent.append(gap)

    return {
        "n": valori_n,
        "gap_percent": gap_percent,
    }
