"""Etapa 3 — Inferência no modelo independente (t = 40): diagnóstica e importâncias."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib.pyplot as plt
from scipy import stats

from hebn.config import CENARIO_PRINCIPAL
from hebn.dados import CORE, EVENTOS, carregar_eventos, cenarios
from hebn.dematel import CENTRALIDADE_ARTIGO
from hebn.graficos import COR_CORE, COR_OUTROS
from hebn.importancia import importancias
from hebn.rede import construir_rede, inferencia
from hebn.saida import Log, registrar, salvar_fig, salvar_tabela

log = Log("etapa3_inferencia")
df = carregar_eventos()
FP = cenarios()[CENARIO_PRINCIPAL]
inf_ind = inferencia(construir_rede(FP))

imp, P = importancias(inf_ind, FP)
imp["Rank FV"] = imp["FV"].rank(ascending=False).astype(int)
imp = imp.sort_values("FV", ascending=False)
log(f"P(FAULT, t=40) = {P:.4f}")
log.tabela(imp.head(15), "Importâncias — top 15 por Fussell-Vesely")
salvar_tabela(imp, "03_importancias_independente")

rho, p = stats.spearmanr(imp.loc[EVENTOS, "FV"], df.loc[EVENTOS, "CFP"])
rho2, p2 = stats.spearmanr(imp.loc[CORE, "FV"], [CENTRALIDADE_ARTIGO[x] for x in CORE])
log(f"\nSpearman(FV, CFP) — 35 eventos: ρ = {rho:.3f} (p = {p:.1e})")
log(f"Spearman(FV, centralidade DEMATEL) — 7 core: ρ = {rho2:.3f} (p = {p2:.2f})")

fig, axs = plt.subplots(1, 2, figsize=(14, 4.5))
top = imp.sort_values("P(Xi|FAULT)").tail(15)
axs[0].barh(top.index, top["P(Xi|FAULT)"], color=[COR_CORE if x in CORE else COR_OUTROS for x in top.index])
axs[0].set_title("Inferência diagnóstica: P(Xᵢ = falha | FAULT)  (top 15)")
axs[1].scatter(df["CFP"], imp.loc[df.index, "FV"], c=[COR_CORE if x in CORE else "#90a4ae" for x in df.index])
for x in CORE:
    axs[1].annotate(x, (df.loc[x, "CFP"], imp.loc[x, "FV"]), fontsize=8, xytext=(3, 3),
                    textcoords="offset points")
axs[1].set_xlabel("CFP"); axs[1].set_ylabel("Fussell-Vesely"); axs[1].set_title("Importância FV × CFP")
fig.tight_layout()
salvar_fig(fig, "03_diagnostico_e_FV")

registrar(P_fault_40=P, diag_top=imp["P(Xi|FAULT)"].idxmax(), diag_top_valor=imp["P(Xi|FAULT)"].max(),
          top5_FV=imp.index[:5].tolist(), spearman_FV_CFP=rho,
          spearman_FV_centralidade=rho2, spearman_FV_centralidade_p=p2,
          RAW_ind=imp["RAW"].iloc[0])
log.fechar()
