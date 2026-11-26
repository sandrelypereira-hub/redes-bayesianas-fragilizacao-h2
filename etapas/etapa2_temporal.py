"""Etapa 2 — Temporalização (T = 40 anos, exponencial): λi, R(t), MTTF, B10."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from hebn.config import CENARIO_PRINCIPAL, T_MISSAO
from hebn.dados import carregar_eventos, cenarios
from hebn.rede import RAMOS, construir_rede, inferencia, p_falha
from hebn.saida import Log, registrar, salvar_fig, salvar_tabela
from hebn.temporal import metricas_independente, p_em_t, taxas

log = Log("etapa2_temporal")
CEN = cenarios()
LAM = {c: taxas(CEN[c]) for c in CEN}
lam = LAM[CENARIO_PRINCIPAL]

df = carregar_eventos()
df["lambda_A"] = pd.Series(LAM["A"]); df["lambda_B"] = pd.Series(LAM["B"])
tab_lam = df[["CFP", "FP_A", "FP_B", "lambda_A", "lambda_B"]].sort_values(
    f"lambda_{CENARIO_PRINCIPAL}", ascending=False)
log.tabela(tab_lam.head(10), "λi (falhas/ano) — 10 maiores", casas=5)
salvar_tabela(tab_lam, "02_taxas_falha")

met = pd.DataFrame({f"Cenário {c}": metricas_independente(LAM[c]) for c in LAM})
log.tabela(met, "Métricas do modelo independente")
salvar_tabela(met, "02_metricas_independente")

log("\nValidação R(t) analítico × BN (cenário principal):")
val = []
for t in [5, 10, 20, 40]:
    r_bn = 1 - p_falha(inferencia(construir_rede(p_em_t(lam, t))), "FAULT")
    r_an = np.exp(-sum(lam.values()) * t)
    val.append({"t (anos)": t, "R analítico": r_an, "R BN": r_bn})
    log(f"  t = {t:>2} anos | R analítico = {r_an:.6f} | R BN = {r_bn:.6f}")
salvar_tabela(pd.DataFrame(val).set_index("t (anos)"), "02_validacao_R_t")

tempos = np.linspace(0, T_MISSAO, 401)
fig, ax = plt.subplots(figsize=(9, 4.5))
for c, estilo in [("A", "--"), ("B", "-")]:
    L = sum(LAM[c].values())
    ax.plot(tempos, np.exp(-L * tempos), estilo, lw=2, label=f"Cenário {c} — MTTF = {1 / L:.1f} anos")
ax.axhline(0.9, color="gray", lw=0.8, ls=":")
ax.set_xlabel("t (anos)"); ax.set_ylabel("R(t)")
ax.set_title("Confiabilidade do tanque — modelo independente"); ax.legend()
salvar_fig(fig, "02_R_t_cenarios")

contrib = pd.DataFrame({f"% de Λ — cenário {c}":
                        {r: 100 * sum(LAM[c][x] for x in xs) / sum(LAM[c].values())
                         for r, xs in RAMOS.items()} for c in LAM})
log.tabela(contrib, "Contribuição de cada ramo para Λ (%)", casas=1)
salvar_tabela(contrib, "02_contribuicao_ramos")

fig, ax = plt.subplots(figsize=(8, 4))
contrib.plot.barh(ax=ax)
ax.set_xlabel("% da taxa de falha do sistema"); ax.invert_yaxis()
ax.set_title("Contribuição dos ramos da árvore para Λ")
salvar_fig(fig, "02_contribuicao_ramos")

c = f"Cenário {CENARIO_PRINCIPAL}"
registrar(Lambda=met.loc["Λ (1/ano)", c], R40_ind=met.loc["R(40)", c],
          MTTF_ind=met.loc["MTTF (anos)", c], B10_ind=met.loc["B10 (anos)", c],
          MTTF_ind_A=met.loc["MTTF (anos)", "Cenário A"],
          contrib_ramos={k: float(v) for k, v in contrib[f"% de Λ — cenário {CENARIO_PRINCIPAL}"].items()})
log.fechar()
