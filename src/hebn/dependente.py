"""Etapa 4.3–4.5 — Modelo dependente (Noisy-OR calibrado) e confiabilidade exata.

P(Xi = falha | pais) = 1 - (1 - ℓi) Π_{j em falha} (1 - q_ij),  q_ij = κ · t̂_ij.
O leak ℓi é calibrado em t = T para que a marginal de cada evento continue igual a FPi.
"""
import itertools
from dataclasses import dataclass

import numpy as np
from scipy import integrate, optimize

from .config import CENARIO_PRINCIPAL, FRACAO_KAPPA, T_MISSAO
from .dados import EVENTOS, cenarios
from .dematel import FILHOS, NOS_DEP, T_HAT
from .rede import construir_rede
from .temporal import p_em_t, taxas


def dependencias(kappa):
    d = {}
    for (a, b), t in T_HAT.items():
        d.setdefault(b, {})[a] = kappa * t
    return d


def conjunta_subgrafo(prob_raiz, leaks, dep):
    """Distribuição conjunta exata dos nós do subgrafo dependente (2^n estados)."""
    nos = NOS_DEP
    estados, pesos = [], []
    for combo in itertools.product([0, 1], repeat=len(nos)):
        s = dict(zip(nos, combo))
        w = 1.0
        for n in nos:
            if n in dep:
                p_ok = 1 - leaks[n]
                for pai, q in dep[n].items():
                    if s[pai] == 1:
                        p_ok *= (1 - q)
                pf = 1 - p_ok
            else:
                pf = prob_raiz[n]
            w *= pf if s[n] == 1 else (1 - pf)
        estados.append(combo)
        pesos.append(w)
    return np.array(estados), np.array(pesos)


def marginais_dep(prob_raiz, leaks, dep):
    E, W = conjunta_subgrafo(prob_raiz, leaks, dep)
    return {n: float(W[E[:, i] == 1].sum()) for i, n in enumerate(NOS_DEP)}


def calibrar_leaks(fp_alvo, dep):
    """ℓ tal que a marginal de cada filho = FP alvo; None se inviável (ℓ < 0)."""
    leaks = {}
    for f in FILHOS:
        def erro(l):
            lk = {**leaks, f: l}
            for g in FILHOS:
                lk.setdefault(g, 0.0)
            return marginais_dep(fp_alvo, lk, dep)[f] - fp_alvo[f]
        if erro(0.0) > 0:
            return None
        leaks[f] = optimize.brentq(erro, 0.0, 0.999999, xtol=1e-12)
    return leaks


def kappa_maximo(fp_alvo):
    lo, hi = 0.0, 1.0
    if calibrar_leaks(fp_alvo, dependencias(1.0)) is not None:
        return 1.0
    for _ in range(40):
        mid = (lo + hi) / 2
        if calibrar_leaks(fp_alvo, dependencias(mid)) is None:
            hi = mid
        else:
            lo = mid
    return lo


@dataclass
class Modelo:
    """Parâmetros completos de um cenário (independente + dependente)."""
    cenario: str
    fp: dict
    lam: dict          # taxas dos eventos (modelo independente)
    kappa_max: float
    kappa: float
    dep: dict          # filho -> {pai: q}
    leak40: dict       # ℓi em t = T
    lam_intr: dict     # taxa intrínseca dos filhos

    # --------- redes ----------
    def rede_independente(self, t=T_MISSAO, lam_ind=None, q_fault=None):
        return construir_rede(p_em_t(lam_ind or self.lam, t), q_fault=q_fault)

    def rede_dependente(self, t=T_MISSAO, lam_ind=None, lam_intr=None, dep=None, q_fault=None):
        lam_ind = lam_ind or self.lam
        lam_intr = lam_intr or self.lam_intr
        dep = dep or self.dep
        p = p_em_t(lam_ind, t)
        leaks = {f: 1 - np.exp(-lam_intr[f] * t) for f in FILHOS}
        return construir_rede(p, dep, leaks, q_fault)

    # --------- confiabilidade exata ----------
    def R_t(self, t, lam_ind=None, lam_intr=None, dep=None, dependente=True):
        """FAULT = OR de todos os eventos básicos, logo
        R(t) = Π_{i independentes}(1 - pi(t)) × P(todos os nós dependentes = ok)."""
        lam_ind = lam_ind or self.lam
        p = p_em_t(lam_ind, t)
        if not dependente:
            return float(np.prod([1 - p[x] for x in EVENTOS]))
        lam_intr = lam_intr or self.lam_intr
        dep = dep or self.dep
        leaks = {f: 1 - np.exp(-lam_intr[f] * t) for f in FILHOS}
        E, W = conjunta_subgrafo(p, leaks, dep)
        p_todos_ok = W[(E == 0).all(axis=1)].sum()
        resto = np.prod([1 - p[x] for x in EVENTOS if x not in NOS_DEP])
        return float(resto * p_todos_ok)

    def mttf(self, **kw):
        val, _ = integrate.quad(lambda t: self.R_t(t, **kw), 0, np.inf, limit=200)
        return val

    def b10(self, **kw):
        return optimize.brentq(lambda t: self.R_t(t, **kw) - 0.9, 1e-6, 1e4)


def preparar_modelo(cenario=CENARIO_PRINCIPAL, fracao_kappa=FRACAO_KAPPA, fp=None):
    """Monta todos os parâmetros de um cenário (A ou B) para uma fração de κ_max."""
    fp = fp or cenarios()[cenario]
    k_max = kappa_maximo(fp)
    kappa = fracao_kappa * k_max
    dep = dependencias(kappa)
    leak = calibrar_leaks(fp, dep)
    lam_intr = {f: -np.log(1 - max(leak[f], 1e-12)) / T_MISSAO for f in FILHOS}
    return Modelo(cenario, fp, taxas(fp), k_max, kappa, dep, leak, lam_intr)
