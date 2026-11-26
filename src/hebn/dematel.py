"""Etapa 4.1–4.2 — DEMATEL recalculado e arcos causais acíclicos.

As constantes ARCOS, T_HAT, ORDEM_DEP, FILHOS e NOS_DEP são calculadas na importação,
pois dependem apenas dos dados do artigo.
"""
import networkx as nx
import numpy as np
import pandas as pd

ORD_D = ["X2", "X4", "X9", "X28", "X29", "X31", "X35"]

# Matriz de influência direta (Tabela 7 do artigo)
Z = np.array([
    [0.00, 0.60, 0.84, 0.42, 0.20, 0.42, 0.90],
    [0.42, 0.00, 0.24, 0.72, 0.60, 0.24, 0.42],
    [0.72, 0.24, 0.00, 0.60, 0.42, 0.60, 0.24],
    [0.24, 0.60, 0.42, 0.00, 0.72, 0.84, 0.60],
    [0.42, 0.72, 0.24, 0.60, 0.00, 0.42, 0.24],
    [0.24, 0.42, 0.60, 0.84, 0.24, 0.00, 0.72],
    [0.72, 0.24, 0.84, 0.24, 0.42, 0.60, 0.00],
])

# Tabela 9 do artigo
S_ARTIGO = 3.0   # normalização usada no artigo (Seção 3.2.3)
TAB9_ARTIGO = pd.DataFrame({"R (artigo)": [2.48, 1.72, 1.82, 3.02, 1.40, 1.68, 1.95],
                            "C (artigo)": [1.55, 1.86, 2.10, 1.30, 1.58, 1.76, 1.94],
                            "R+C (artigo)": [4.03, 3.58, 3.92, 4.32, 2.98, 3.44, 3.89],
                            "R−C (artigo)": [0.93, -0.14, -0.28, 1.72, -0.18, -0.08, 0.01]},
                           index=ORD_D)
CENTRALIDADE_ARTIGO = TAB9_ARTIGO["R+C (artigo)"].to_dict()

# Cadeias causais da Tabela 10
ARCOS_TAB10 = [("X28", "X2"), ("X2", "X35"),    # C1 corrosão–permeação
               ("X29", "X28"), ("X28", "X31"),  # C2 defeitos de fabricação
               ("X9", "X2"), ("X2", "X28"),     # C3 ambiente–material
               ("X35", "X31"), ("X31", "X28")]  # C4 fadiga dinâmica
CAMINHOS = {"C1 corrosão–permeação": ["X28", "X2", "X35"],
            "C2 defeitos de fabricação": ["X29", "X28", "X31"],
            "C3 ambiente–material": ["X9", "X2", "X28"],
            "C4 fadiga dinâmica": ["X35", "X31", "X28"]}


def raio_espectral(Z, s):
    """Maior |autovalor| de Z/s; a série X + X² + … só converge se for < 1."""
    return float(max(abs(np.linalg.eigvals(Z / s))))


def dematel(Z, s):
    X = Z / s
    Tm = X @ np.linalg.inv(np.eye(len(Z)) - X)
    R, Cc = Tm.sum(1), Tm.sum(0)
    return Tm, pd.DataFrame({"R": R, "C": Cc, "R+C": R + Cc, "R−C": R - Cc}, index=ORD_D)


def orientar(rc, log=None):
    """Em cada par mútuo, mantém o arco que sai do fator de maior R−C."""
    out, removidos = [], []
    for (a, b) in ARCOS_TAB10:
        if (b, a) in ARCOS_TAB10 and rc[a] < rc[b]:
            removidos.append((a, b))
            if log is not None:
                log(f"  removido {a}→{b} (R−C: {a} = {rc[a]:.3f}, {b} = {rc[b]:.3f})")
            continue
        out.append((a, b))
    return out, removidos


# ---- Constantes derivadas (normalização corrigida) -------------------------
S_CORR = max(Z.sum(1).max(), Z.sum(0).max())
T_MAT, TAB_DEM = dematel(Z, S_CORR)
ARCOS, ARCOS_REMOVIDOS = orientar(TAB_DEM["R−C"].to_dict())
ARCOS_ARTIGO, ARCOS_REMOVIDOS_ARTIGO = orientar(TAB9_ARTIGO["R−C (artigo)"].to_dict())
assert nx.is_directed_acyclic_graph(nx.DiGraph(ARCOS))

_idx = {x: i for i, x in enumerate(ORD_D)}
_T_off = T_MAT.copy()
np.fill_diagonal(_T_off, 0)
T_HAT = {(a, b): T_MAT[_idx[a], _idx[b]] / _T_off.max() for a, b in ARCOS}
ORDEM_DEP = list(nx.topological_sort(nx.DiGraph(ARCOS)))
FILHOS = sorted({b for _, b in ARCOS}, key=ORDEM_DEP.index)
NOS_DEP = ORDEM_DEP
