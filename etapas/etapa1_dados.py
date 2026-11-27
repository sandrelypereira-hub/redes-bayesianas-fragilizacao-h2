"""Etapa 1 — Input data: 35 eventos básicos, reavaliação dos FP (Onisawa) e cenários A e B."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from hebn.dados import CORE, EVENTOS, carregar_eventos
from hebn.graficos import fluxograma
from hebn.saida import Log, registrar, salvar_fig, salvar_tabela

log = Log("etapa1_dados")
salvar_fig(fluxograma(), "00_fluxograma_metodologia")

df = carregar_eventos()
entrada = df[["Descricao", "Grupo", "CFP", "FP_A", "FP_B"]].rename(
    columns={"FP_A": "FP cenário A (publicado)", "FP_B": "FP cenário B (Onisawa)"})
log.tabela(entrada, "Dados de entrada (Tabela 4 do artigo base + FP recalculado)")
salvar_tabela(entrada, "01_dados_entrada")

# Reavaliação: exemplo, monotonicidade e efeito no sistema
rho_A, _ = stats.spearmanr(df["CFP"], df["FP_A"])
viol = sum(1 for i in EVENTOS for j in EVENTOS
           if df.loc[i, "CFP"] > df.loc[j, "CFP"] and df.loc[i, "FP_A"] < df.loc[j, "FP_A"])
log(f"\nX1 (CFP = 0,773): FP publicado = {df.loc['X1', 'FP_A']:.3f} | Eq. Onisawa = {df.loc['X1', 'FP_B']:.4f}")
log(f"Spearman(CFP, FP publicado) = {rho_A:.3f}; pares fora de ordem = {viol}")

resumo = pd.DataFrame({
    c: {"Σ FP": df[col].sum(), "P(FAULT) em T": 1 - np.prod(1 - df[col]),
        "Top 7 ∩ core factors": len(set(df[col].nlargest(7).index) & set(CORE))}
    for c, col in [("Cenário A", "FP_A"), ("Cenário B", "FP_B")]})
log.tabela(resumo, "Resumo dos cenários")
salvar_tabela(resumo, "01_resumo_cenarios")

fig, axs = plt.subplots(1, 2, figsize=(13, 4.3), gridspec_kw={"width_ratios": [1, 1.6]})
ordem = df.sort_values("CFP").index
axs[0].plot(df.loc[ordem, "CFP"], df.loc[ordem, "FP_A"], "o", label="Scenario A (published)")
axs[0].plot(df.loc[ordem, "CFP"], df.loc[ordem, "FP_B"], "s-", ms=4, label="Scenario B (Onisawa)")
axs[0].set_xlabel("CFP"); axs[0].set_ylabel("FP"); axs[0].set_yscale("log")
axs[0].set_title("(a) FP versus CFP"); axs[0].legend(fontsize=8)
x = np.arange(len(EVENTOS)); w = 0.4
axs[1].bar(x - w / 2, df["FP_A"], w, label="Scenario A")
axs[1].bar(x + w / 2, df["FP_B"], w, label="Scenario B")
axs[1].set_xticks(x); axs[1].set_xticklabels(EVENTOS, rotation=90, fontsize=7)
axs[1].set_ylabel("FP"); axs[1].set_title("(b) FP by basic event"); axs[1].legend(fontsize=8)
fig.tight_layout()
salvar_fig(fig, "01_FP_cenarios_A_B")

registrar(fp_X1_A=df.loc["X1", "FP_A"], fp_X1_B=df.loc["X1", "FP_B"], spearman_cfp_fpA=rho_A,
          n_violacoes=viol, pfault_A=resumo.loc["P(FAULT) em T", "Cenário A"],
          pfault_B=resumo.loc["P(FAULT) em T", "Cenário B"],
          top7_A_core=resumo.loc["Top 7 ∩ core factors", "Cenário A"],
          top7_B_core=resumo.loc["Top 7 ∩ core factors", "Cenário B"])
log.fechar()
