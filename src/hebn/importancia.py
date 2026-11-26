"""Etapa 3 — Inferência diagnóstica e medidas de importância."""
import pandas as pd

from .dados import EVENTOS
from .rede import p_falha


def importancias(inf, probs):
    """Birnbaum, criticidade, Fussell-Vesely, RAW, RRW e P(Xi | FAULT) para cada evento."""
    P = p_falha(inf, "FAULT")
    linhas = []
    for x in EVENTOS:
        pf1 = p_falha(inf, "FAULT", {x: "falha"})
        pf0 = p_falha(inf, "FAULT", {x: "ok"})
        pdiag = p_falha(inf, x, {"FAULT": "falha"})
        ib = pf1 - pf0
        linhas.append({"Evento": x, "p_i": probs[x], "P(Xi|FAULT)": pdiag,
                       "Birnbaum": ib, "Criticidade": ib * probs[x] / P,
                       "FV": (P - pf0) / P, "RAW": pf1 / P, "RRW": P / pf0})
    return pd.DataFrame(linhas).set_index("Evento"), P
