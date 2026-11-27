"""Etapa 3 — Mission time (T = 40 anos) e lei exponencial: λi, R(t), MTTF, B10."""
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
from hebn.temporal import R_ind, metricas_independente, p_em_t, taxas

log = Log("etapa3_tempo")
CEN = cenarios()
LAM = {c: taxas(CEN[c]) for c in CEN}
lam = LAM[CENARIO_PRINCIPAL]

df = carregar_eventos()
tab = pd.DataFrame({"CFP": df["CFP"], "FP_B": df["FP_B"], "λ_B (1/ano)": pd.Series(LAM["B"]),
                    "FP_A": df["FP_A"], "λ_A (1/ano)": pd.Series(LAM["A"])}).sort_values(
    "λ_B (1/ano)", ascending=False)
log.tabela(tab.head(10), "Taxas de falha — 10 maiores (cenário B)", casas=5)
salvar_tabela(tab, "03_taxas_falha", casas=8)

met = pd.DataFrame({f"Cenário {c}": metricas_independente(LAM[c]) for c in LAM})
log.tabela(met, "Métricas de confiabilidade (T = 40 anos)")
salvar_tabela(met, "03_metricas_confiabilidade")

val = []
for t in [5, 10, 20, 30, 40]:
    r_bn = 1 - p_falha(inferencia(construir_rede(p_em_t(lam, t))), "FAULT")
    val.append({"t (anos)": t, "R(t) analítico": float(R_ind(t, lam)), "R(t) BN": r_bn})
val = pd.DataFrame(val).set_index("t (anos)")
val["Diferença"] = (val["R(t) analítico"] - val["R(t) BN"]).abs()
log.tabela(val, "Verificação R(t): analítico × BN (cenário B)", casas=6)
salvar_tabela(val, "03_verificacao_R_t", casas=10)

contrib = pd.DataFrame({f"% de Λ — cenário {c}":
                        {r: 100 * sum(LAM[c][x] for x in xs) / sum(LAM[c].values()) for r, xs in RAMOS.items()}
                        for c in LAM})
log.tabela(contrib, "Contribuição dos ramos para Λ (%)", casas=1)
salvar_tabela(contrib, "03_contribuicao_ramos")

tempos = np.linspace(0, 80, 801)
fig, axs = plt.subplots(1, 2, figsize=(13, 4.4))
for c, estilo in [("A", "--"), ("B", "-")]:
    L = sum(LAM[c].values())
    axs[0].plot(tempos, np.exp(-L * tempos), estilo, lw=2,
                label=f"Scenario {c} (MTTF = {1 / L:.1f} y; B10 = {-np.log(0.9) / L:.1f} y)")
axs[0].axhline(0.9, color="gray", lw=0.8, ls=":")
axs[0].axvline(T_MISSAO, color="gray", lw=0.8, ls="--")
axs[0].text(T_MISSAO + 0.8, 0.95, "T = 40 y", fontsize=8, color="gray")
axs[0].set_xlabel("t (years)"); axs[0].set_ylabel("R(t)"); axs[0].set_ylim(0, 1.02)
axs[0].set_title("(a) System reliability — independent BN"); axs[0].legend(fontsize=8)
ramos_en = ["E1 Hydrogen bubble formation", "E2 Hydrogen-induced cracking",
            "E3 Stress-dominated failure", "E4 Cyclic loading / thermal stress"]
y = np.arange(4); h = 0.38
axs[1].barh(y - h / 2, contrib.iloc[:, 0], h, label="Scenario A")
axs[1].barh(y + h / 2, contrib.iloc[:, 1], h, label="Scenario B")
axs[1].set_yticks(y); axs[1].set_yticklabels(ramos_en, fontsize=9); axs[1].invert_yaxis()
axs[1].set_xlabel("Share of system failure rate Λ (%)"); axs[1].set_title("(b) Contribution of each branch")
axs[1].legend(fontsize=8)
fig.tight_layout()
salvar_fig(fig, "03_R_t_e_ramos")

c = f"Cenário {CENARIO_PRINCIPAL}"
registrar(Lambda_B=met.loc["Λ (1/ano)", c], R40_B=met.loc["R(40)", c], MTTF_B=met.loc["MTTF (anos)", c],
          B10_B=met.loc["B10 (anos)", c], MTTF_A=met.loc["MTTF (anos)", "Cenário A"],
          B10_A=met.loc["B10 (anos)", "Cenário A"], R40_A=met.loc["R(40)", "Cenário A"],
          dif_R_max=val["Diferença"].max(),
          contrib_B={k: v for k, v in contrib[f"% de Λ — cenário {CENARIO_PRINCIPAL}"].items()})
log.fechar()
