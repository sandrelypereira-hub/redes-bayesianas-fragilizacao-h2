"""Etapa 0 — Dados de entrada: Tabela 4, recálculo dos FP por Onisawa, cenários A e B."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from hebn.dados import CORE, EVENTOS, carregar_eventos
from hebn.saida import Log, registrar, salvar_fig, salvar_tabela

log = Log("etapa0_dados")
df = carregar_eventos()

# 0.2 — Verificação da Eq. 2 com o exemplo do próprio artigo
log("Exemplo X1 (CFP = 0.773):")
log(f"  FP publicado (Tabela 4)        = {df.loc['X1', 'FP_A']:.4f}")
log(f"  Eq. 2 (Onisawa, raiz cúbica)   = {df.loc['X1', 'FP_B']:.4f}")
log(f"  Eq. 10 (sem raiz cúbica)       = {df.loc['X1', 'FP_eq10']:.4f}")

rho_A, _ = stats.spearmanr(df["CFP"], df["FP_A"])
viol = [(i, j) for i in EVENTOS for j in EVENTOS
        if df.loc[i, "CFP"] > df.loc[j, "CFP"] and df.loc[i, "FP_A"] < df.loc[j, "FP_A"]]
log(f"\nSpearman(CFP, FP_A) = {rho_A:.3f}  (fórmula exige 1.000)")
log(f"Pares que violam a monotonicidade na Tabela 4: {len(viol)}  ex.: {viol[:5]}")
salvar_tabela(df[["Descricao", "Grupo", "CFP", "FP_A", "FP_B", "FP_eq10"]], "00_eventos_basicos_FP")
pd.DataFrame(viol, columns=["Evento i (maior CFP)", "Evento j (menor CFP)"]).to_csv(
    Path(__file__).resolve().parents[1] / "resultados" / "tabelas" / "00_violacoes_monotonicidade.csv",
    index=False, encoding="utf-8-sig")


# 0.3 — Comparação dos cenários
def resumo_cenario(fp):
    p_fault = 1 - np.prod(1 - fp)
    return pd.Series({"Soma FP": fp.sum(), "P(FAULT) em T": p_fault, "R(T)": 1 - p_fault})


comp = pd.DataFrame({"A (Tabela 4)": resumo_cenario(df["FP_A"]),
                     "B (Onisawa)": resumo_cenario(df["FP_B"])})
log.tabela(comp, "Comparação dos cenários A e B")
salvar_tabela(comp, "00_comparacao_cenarios")

top7_A = list(df["FP_A"].sort_values(ascending=False).index[:7])
top7_B = list(df["FP_B"].sort_values(ascending=False).index[:7])
log("\nTop 7 por FP — cenário A:", top7_A)
log("Top 7 por FP — cenário B:", top7_B)
log("Core factors DEMATEL     :", CORE)
log(f"Coincidência A ∩ core: {len(set(top7_A) & set(CORE))}/7 | "
    f"B ∩ core: {len(set(top7_B) & set(CORE))}/7")

fig, axs = plt.subplots(1, 2, figsize=(14, 4.5))
ordem = df.sort_values("CFP").index
axs[0].plot(df.loc[ordem, "CFP"], df.loc[ordem, "FP_A"], "o", label="A — Tabela 4")
axs[0].plot(df.loc[ordem, "CFP"], df.loc[ordem, "FP_B"], "s-", label="B — Onisawa (Eq. 2)")
axs[0].set_xlabel("CFP"); axs[0].set_ylabel("FP"); axs[0].set_yscale("log")
axs[0].set_title("FP × CFP: a Tabela 4 não segue a Eq. 2"); axs[0].legend()
x = np.arange(len(EVENTOS)); w = 0.4
axs[1].bar(x - w / 2, df["FP_A"], w, label="A")
axs[1].bar(x + w / 2, df["FP_B"], w, label="B")
axs[1].set_xticks(x); axs[1].set_xticklabels(EVENTOS, rotation=90, fontsize=7)
axs[1].set_ylabel("FP"); axs[1].set_title("FP por evento básico"); axs[1].legend()
fig.tight_layout()
salvar_fig(fig, "00_FP_cenarios_A_B")

registrar(spearman_cfp_fpA=rho_A, n_violacoes=len(viol),
          pfault_A=comp.loc["P(FAULT) em T", "A (Tabela 4)"],
          pfault_B=comp.loc["P(FAULT) em T", "B (Onisawa)"],
          top7_A=top7_A, top7_B=top7_B,
          top7_A_core=len(set(top7_A) & set(CORE)), top7_B_core=len(set(top7_B) & set(CORE)),
          fp_X1_A=df.loc["X1", "FP_A"], fp_X1_B=df.loc["X1", "FP_B"], fp_X1_eq10=df.loc["X1", "FP_eq10"])
log.fechar()
