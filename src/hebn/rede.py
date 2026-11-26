"""Etapa 1 — Mapeamento árvore de falhas → Rede Bayesiana."""
import itertools

import numpy as np

try:
    from pgmpy.models import DiscreteBayesianNetwork as BN
except ImportError:  # versões antigas do pgmpy
    from pgmpy.models import BayesianNetwork as BN
from pgmpy.factors.discrete import TabularCPD
from pgmpy.inference import VariableElimination

from .config import ESTADOS
from .dados import EVENTOS

# Estrutura da árvore de falhas (Fig. 4 do artigo): filho -> pais
ESTRUTURA = {
    "E1":  ["X1", "X2", "X3", "X4", "X5", "X6", "X7"],
    "E5":  ["X8", "X9", "X10", "X11", "X12"],
    "E10": [f"X{i}" for i in range(13, 24)],
    "E11": ["X24", "X25"],
    "E6":  ["E10", "E11"],
    "E2":  ["E5", "E6"],
    "E7":  ["X26", "X27", "X28", "X29", "X30"],
    "E8":  ["X31", "X32"],
    "E3":  ["E7", "E8"],
    "E9":  ["X33", "X34", "X35"],
    "E4":  ["E9"],
    "FAULT": ["E1", "E2", "E3", "E4"],
}
DESC_INTERM = {
    "E1": "Hydrogen bubble formation", "E2": "Hydrogen-induced cracking",
    "E3": "Stress-dominated failure",  "E4": "Cyclic loading / thermal stress",
    "E5": "Environmental factors",     "E6": "Material factors",
    "E7": "External stress",           "E8": "Residual stress",
    "E9": "H2 charging/discharging cycles",
    "E10": "Defects in material composition", "E11": "Harsh service environment",
    "FAULT": "HE failure of the tank",
}
INTERMEDIARIOS = [n for n in ESTRUTURA if n != "FAULT"]

# Ramos principais (para decompor a taxa de falha do sistema)
RAMOS = {"E1 — Bolhas de H2": ESTRUTURA["E1"],
         "E2 — Trincamento induzido": ESTRUTURA["E5"] + ESTRUTURA["E10"] + ESTRUTURA["E11"],
         "E3 — Tensões": ESTRUTURA["E7"] + ESTRUTURA["E8"],
         "E4 — Carregamento cíclico": ESTRUTURA["E9"]}


def cpt_raiz(no, p_falha):
    return TabularCPD(no, 2, [[1 - p_falha], [p_falha]], state_names={no: ESTADOS})


def cpt_noisy_or(no, pais, q, leak=0.0):
    """P(falha | pais) = 1 - (1 - leak) * prod_{j em falha} (1 - q_j).

    q = 1 para todos os pais e leak = 0  →  porta OR determinística.
    """
    cols = []
    for combo in itertools.product([0, 1], repeat=len(pais)):   # 0 = ok, 1 = falha
        p_ok = 1 - leak
        for estado, qj in zip(combo, q):
            if estado == 1:
                p_ok *= (1 - qj)
        cols.append(1 - p_ok)
    cols = np.array(cols)
    return TabularCPD(no, 2, [1 - cols, cols],
                      evidence=list(pais), evidence_card=[2] * len(pais),
                      state_names={no: ESTADOS, **{p: ESTADOS for p in pais}})


def construir_rede(p_basicos, dependencias=None, leaks=None, q_fault=None):
    """Constrói a BN.

    p_basicos   : dict Xi -> P(falha) (nós sem pais causais)
    dependencias: dict filho -> {pai: q}  (arcos causais entre eventos básicos)
    leaks       : dict filho -> leak      (probabilidade intrínseca do filho)
    q_fault     : None (OR determinística em FAULT) ou float (Noisy-OR em FAULT)
    """
    dependencias = dependencias or {}
    arestas = [(p, f) for f, pais in ESTRUTURA.items() for p in pais]
    arestas += [(p, f) for f, d in dependencias.items() for p in d]
    modelo = BN(arestas)
    cpds = []
    for x in EVENTOS:
        if x in dependencias:
            pais = list(dependencias[x])
            cpds.append(cpt_noisy_or(x, pais, [dependencias[x][p] for p in pais], leaks[x]))
        else:
            cpds.append(cpt_raiz(x, p_basicos[x]))
    for no, pais in ESTRUTURA.items():
        q = [q_fault] * len(pais) if (no == "FAULT" and q_fault is not None) else [1.0] * len(pais)
        cpds.append(cpt_noisy_or(no, pais, q))
    modelo.add_cpds(*cpds)
    assert modelo.check_model()
    return modelo


def inferencia(modelo):
    return VariableElimination(modelo)


def p_falha(inf, no, evidencia=None):
    q = inf.query([no], evidence=evidencia or {}, show_progress=False)
    return float(q.get_value(**{no: "falha"}))


def marginais_basicos(inf):
    return {x: p_falha(inf, x) for x in EVENTOS}
