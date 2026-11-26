"""Etapa 2 — Temporalização exponencial (modelo independente)."""
import numpy as np

from .config import T_MISSAO


def taxas(fp_dict, T=T_MISSAO):
    """λi = -ln(1 - FPi) / T."""
    return {x: -np.log(1 - p) / T for x, p in fp_dict.items()}


def p_em_t(lam_dict, t):
    """pi(t) = 1 - exp(-λi t)."""
    return {x: 1 - np.exp(-l * t) for x, l in lam_dict.items()}


def metricas_independente(lam_dict, T=T_MISSAO):
    L = sum(lam_dict.values())
    return {"Λ (1/ano)": L, f"R({T:.0f})": np.exp(-L * T),
            "MTTF (anos)": 1 / L, "B10 (anos)": -np.log(0.9) / L}
