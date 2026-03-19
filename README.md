# TSP Project - Laborator #04 (IA-C)

Acest proiect implementeaza rezolvarea **Traveling Salesman Problem (TSP)** prin:

- **Backtracking** (cu 4 moduri de oprire)
- **Nearest Neighbor (manual)**
- **Nearest Neighbor (varianta compatibila cu aima3)**
- **Experimente de performanta + grafice**
- **Script automat de validare** pentru compararea rezultatelor NN manual vs NN aima

---

## 1) Structura proiectului

```text
tsp_proiect/
├── main.py
├── io_utils.py
├── backtracking.py
├── nearest_neighbor.py
├── nn_aima.py
├── performance.py
├── test_nn_consistency.py
├── requirements.txt
├── orase.txt
└── orase5.txt
```

---

## 2) Cerinte

- Python 3.10+ (recomandat 3.11)
- Pachete Python din `requirements.txt`

Instalare dependinte:

```bash
pip install -r requirements.txt
```

---

## 3) Formatul fisierului de intrare

Fisierul trebuie sa contina:

1. Pe prima linie: `N` (numarul de orase)
2. Urmatoarele `N` linii: matricea de distante `N x N`

Exemplu (`orase.txt`):

```text
4
0 10 15 20
10 0 35 25
15 35 0 30
20 25 30 0
```

---

## 4) Rulare aplicatie

### 4.1 Backtracking

#### Prima solutie gasita

```bash
python main.py orase.txt --algoritm bt --mod prima
```

#### Solutie optima (exhaustiv)

```bash
python main.py orase.txt --algoritm bt --mod toate
```

#### Oprire dupa timp (secunde)

```bash
python main.py orase.txt --algoritm bt --mod timp --timp 60
```

#### Oprire dupa Y solutii complete

```bash
python main.py orase.txt --algoritm bt --mod y_solutii --y 10
```

---

### 4.2 Nearest Neighbor (manual)

#### Single start

```bash
python main.py orase5.txt --algoritm nn --mod prima --start 0
```

#### Multistart (Y = N starturi)

```bash
python main.py orase5.txt --algoritm nn --mod y_solutii
```

#### Timp fix

```bash
python main.py orase5.txt --algoritm nn --mod timp --timp 10
```

---

### 4.3 Nearest Neighbor (aima-compatible)

#### Single start

```bash
python main.py orase5.txt --algoritm nn_aima --mod prima --start 0
```

#### Multistart

```bash
python main.py orase5.txt --algoritm nn_aima --mod y_solutii
```

> Nota: in unele versiuni `aima3` de pe PyPI, functia `nearest_neighbor_tsp` nu este exportata direct.
> Proiectul include fallback compatibil in `nn_aima.py`, deci comenzile raman functionale.

---

## 5) Rulare experimente si grafice

### Grafic principal (timpi de executie)

```bash
python main.py --algoritm perf
```

Genereaza:

- `comparare_performanta.png`

### Grafice complete (timpi + calitate + gap)

```bash
python main.py --algoritm perf --grafice-extra
```

Genereaza:

- `comparare_performanta.png`
- `calitate_timp_fix.png`
- `gap_fata_optim.png`

> Atentie: `--grafice-extra` poate dura mai mult, deoarece include experimente cu bugete de timp (ex: 1, 2, 5 minute).

---

## 6) Testare automata

Scriptul verifica consistenta intre:

- NN manual (`nearest_neighbor.py`)
- NN aima-compatible (`nn_aima.py`)

Rulare:

```bash
python test_nn_consistency.py --random-cases 30 --min-n 4 --max-n 10 --seed 42
```

Rezultat asteptat:

- `Failed suites: 0`
- `Rezultat: PASS`

---

## 7) Parametri utili

Parametri disponibili in `main.py`:

- `--algoritm [bt|nn|nn_aima|perf]`
- `--mod [prima|toate|timp|y_solutii]`
- `--timp <secunde>`
- `--y <numar_solutii>`
- `--start <oras_start>`
- `--random-n <N>` (genereaza instanta random)
- `--seed <seed_random>`
- `--grafice-extra` (doar cu `--algoritm perf`)

Exemplu instanta random fara fisier:

```bash
python main.py --algoritm nn --mod y_solutii --random-n 12 --seed 42
```

---

## 8) Troubleshooting

### `aima3` este instalat, dar `nn_aima` dadea eroare

Cauza probabila: versiunea instalata nu include simbolul `nearest_neighbor_tsp`.

Solutie in proiect:

- `nn_aima.py` foloseste functia din biblioteca daca exista
- altfel aplica fallback compatibil nearest-neighbor

### Graficele nu se genereaza

Verifica:

- ai instalat `matplotlib`
- rulezi comanda din folderul proiectului `tsp_proiect`
- ai permisiuni de scriere in director

---

## 9) Licenta

Acest proiect este realizat in scop educational (laborator IA-C).
