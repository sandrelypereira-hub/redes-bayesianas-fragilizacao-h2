"""Etapa 4 — Inference.

4.1 Análise qualitativa: cortes mínimos, caminhos mínimos e estrutura.
4.2 Análise quantitativa: predição, R(t), diagnóstico e medidas de importância.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from hebn.config import CENARIO_PRINCIPAL, T_MISSAO
from hebn.dados import CORE, EVENTOS, GRUPO, carregar_eventos, cenarios
from hebn.graficos import COR_CORE, COR_OUTROS
from hebn.importancia import importancias
from hebn.qualitativa import caminho_ate_topo, mocus
from hebn.rede import ESTRUTURA, construir_rede, inferencia, p_falha
from hebn.saida import Log, registrar, salvar_fig, salvar_tabela
from hebn.temporal import p_em_t, taxas

log = Log("etapa4_inferencia")
df = carregar_eventos()
FP = cenarios()[CENARIO_PRINCIPAL]
lam = taxas(FP)
RAMO = {x: caminho_ate_topo(x)[-2] for x in EVENTOS}   # E1..E4 imediatamente abaixo de FAULT

# =============================================================================
# 4.1 ANÁLISE QUALITATIVA
# =============================================================================
log("=" * 70 + "\n4.1 ANÁLISE QUALITATIVA\n" + "=" * 70)
cortes = mocus()
caminhos = mocus(dual=True)
ordens = pd.Series([len(c) for c in cortes]).value_counts().sort_index()
log(f"Cortes mínimos: {len(cortes)} | ordens: {ordens.to_dict()}")
log(f"Caminhos mínimos: {len(caminhos)} | tamanhos: {[len(c) for c in caminhos]}")

linhas = []
for i, c in enumerate(sorted(cortes, key=lambda c: -np.prod([FP[x] for x in c])), 1):
    x = sorted(c)[0] if len(c) == 1 else None
    linhas.append({"Corte": f"MCS{i}", "Eventos": ", ".join(sorted(c)), "Ordem": len(c),
                   "Porta imediata": GRUPO.get(x, "-") if x else "-",
                   "Ramo": RAMO.get(x, "-") if x else "-",
                   "Caminho até o topo": " → ".join(caminho_ate_topo(x)) if x else "-",
                   "Profundidade": len(caminho_ate_topo(x)) - 1 if x else np.nan,
                   "P(corte) em T": float(np.prod([FP[e] for e in c]))})
mcs = pd.DataFrame(linhas).set_index("Corte")
mcs["Participação em Λ (%)"] = 100 * pd.Series({k: sum(lam[e] for e in r.split(", "))
                                                 for k, r in mcs["Eventos"].items()}) / sum(lam.values())
mcs["Acumulado (%)"] = mcs["Participação em Λ (%)"].cumsum()
log.tabela(mcs.head(12), "Cortes mínimos ordenados por probabilidade (12 primeiros)")
salvar_tabela(mcs, "04a_cortes_minimos")

n50 = int((mcs["Acumulado (%)"] < 50).sum() + 1)
n80 = int((mcs["Acumulado (%)"] < 80).sum() + 1)
log(f"Cortes necessários para 50% de Λ: {n50} | para 80%: {n80}")
core_share = mcs.loc[mcs["Eventos"].isin(CORE), "Participação em Λ (%)"].sum()
log(f"Participação dos 7 core factors em Λ: {core_share:.1f}%")

por_porta = mcs.groupby("Porta imediata").agg(**{"Nº de cortes": ("Ordem", "size"),
                                                 "Participação em Λ (%)": ("Participação em Λ (%)", "sum")})
por_ramo = mcs.groupby("Ramo").agg(**{"Nº de cortes": ("Ordem", "size"),
                                      "Participação em Λ (%)": ("Participação em Λ (%)", "sum")})
log.tabela(por_ramo, "Cortes mínimos por ramo", casas=1)
log.tabela(por_porta, "Cortes mínimos por porta imediata", casas=1)
salvar_tabela(por_ramo, "04a_cortes_por_ramo")
salvar_tabela(por_porta, "04a_cortes_por_porta")

# Importância estrutural (Birnbaum com todas as probabilidades = 0,5)
inf_s = inferencia(construir_rede({x: 0.5 for x in EVENTOS}))
I_s = {x: p_falha(inf_s, "FAULT", {x: "falha"}) - p_falha(inf_s, "FAULT", {x: "ok"}) for x in EVENTOS}
I_s = pd.Series(I_s, name="Importância estrutural")
log(f"Importância estrutural: mín = {I_s.min():.3e}, máx = {I_s.max():.3e} "
    f"(todos iguais: {np.allclose(I_s, I_s.iloc[0])})")
prof = mcs.set_index("Eventos")["Profundidade"]
log(f"Profundidade dos eventos até o topo: {prof.value_counts().sort_index().to_dict()}")

fig, axs = plt.subplots(1, 2, figsize=(13, 4.5), gridspec_kw={"width_ratios": [1, 1.5]})
ordem_portas = ["E1", "E5", "E10", "E11", "E7", "E8", "E9"]
pp = por_porta.reindex(ordem_portas)
axs[0].bar(pp.index, pp["Nº de cortes"], color="#9DB4CC", label="Number of MCS")
ax2 = axs[0].twinx()
ax2.plot(pp.index, pp["Participação em Λ (%)"], "o-", color="#B03A2E", label="Share of Λ (%)")
axs[0].set_ylabel("Number of first-order MCS"); ax2.set_ylabel("Share of Λ (%)", color="#B03A2E")
ax2.grid(False); axs[0].set_xlabel("Immediate gate")
axs[0].set_title("(a) Minimal cut sets by gate (scenario B)")
x = np.arange(1, len(mcs) + 1)
cores = [COR_CORE if e in CORE else COR_OUTROS for e in mcs["Eventos"]]
axs[1].bar(x, mcs["Participação em Λ (%)"], color=cores)
axs[1].set_xticks(x); axs[1].set_xticklabels(mcs["Eventos"], rotation=90, fontsize=7)
ax3 = axs[1].twinx()
ax3.plot(x, mcs["Acumulado (%)"], "-", color="#333", lw=1.5)
for lim in (50, 80):
    ax3.axhline(lim, color="gray", ls=":", lw=0.8)
ax3.set_ylim(0, 105); ax3.set_ylabel("Cumulative share (%)"); ax3.grid(False)
axs[1].set_ylabel("Share of Λ (%)")
axs[1].set_title("(b) Pareto of minimal cut sets (blue = DEMATEL core factors)")
fig.tight_layout()
salvar_fig(fig, "04a_cortes_minimos")

registrar(n_mcs=len(cortes), ordem_mcs=ordens.to_dict(), n_caminhos=len(caminhos),
          tamanho_caminho=len(caminhos[0]), n50=n50, n80=n80, core_share=core_share,
          I_estrutural=float(I_s.iloc[0]), I_estrutural_iguais=bool(np.allclose(I_s, I_s.iloc[0])),
          profundidades=prof.value_counts().sort_index().to_dict(),
          por_ramo=por_ramo.to_dict(orient="index"))

# =============================================================================
# 4.2 ANÁLISE QUANTITATIVA
# =============================================================================
log("\n" + "=" * 70 + "\n4.2 ANÁLISE QUANTITATIVA\n" + "=" * 70)
inf = inferencia(construir_rede(FP))

# Predição ao longo do tempo
tempos = [5, 10, 20, 30, 40]
pred = {}
for t in tempos:
    it = inferencia(construir_rede(p_em_t(lam, t)))
    pred[t] = {n: p_falha(it, n) for n in ["FAULT", "E1", "E2", "E3", "E4"]}
pred = pd.DataFrame(pred).T.rename_axis("t (anos)")
pred["R(t)"] = 1 - pred["FAULT"]
log.tabela(pred, "Inferência preditiva: P(falha) dos ramos e do topo ao longo do tempo")
salvar_tabela(pred, "04b_predicao_tempo")

# Diagnóstico
prior_ramo = {r: p_falha(inf, r) for r in ["E1", "E2", "E3", "E4"]}
post_ramo = {r: p_falha(inf, r, {"FAULT": "falha"}) for r in prior_ramo}
diag_ramo = pd.DataFrame({"P(Ei) a priori": prior_ramo, "P(Ei | FAULT)": post_ramo})
diag_ramo["Razão"] = diag_ramo["P(Ei | FAULT)"] / diag_ramo["P(Ei) a priori"]
log.tabela(diag_ramo, "Diagnóstico por ramo (t = 40)")
salvar_tabela(diag_ramo, "04b_diagnostico_ramos")

# Diagnóstico dado o modo de falha observado (evidência num ramo: E1..E4 = falha)
lin = []
for r in ["E1", "E2", "E3", "E4"]:
    p_r = p_falha(inf, r)
    for x in [e for e in EVENTOS if RAMO[e] == r]:
        lin.append({"Modo observado": r, "Evento": x, "p_i": FP[x],
                    "P(Xi | FAULT)": p_falha(inf, x, {"FAULT": "falha"}),
                    "P(Xi | modo = falha)": p_falha(inf, x, {r: "falha"}), "P(modo)": p_r})
diag_modo = pd.DataFrame(lin).sort_values(["Modo observado", "P(Xi | modo = falha)"], ascending=[True, False])
diag_modo["Ganho vs. só FAULT"] = diag_modo["P(Xi | modo = falha)"] / diag_modo["P(Xi | FAULT)"]
top_modo = diag_modo.groupby("Modo observado").head(3).set_index(["Modo observado", "Evento"])
log.tabela(top_modo, "Diagnóstico dado o modo de falha observado (3 eventos mais prováveis por ramo)")
salvar_tabela(diag_modo.set_index(["Modo observado", "Evento"]), "04b_diagnostico_por_modo")

imp, P = importancias(inf, FP)
imp["Razão P(Xi|F)/p_i"] = imp["P(Xi|FAULT)"] / imp["p_i"]
imp["Rank FV"] = imp["FV"].rank(ascending=False, method="min").astype(int)
imp["Core factor"] = imp.index.isin(CORE)
imp = imp.sort_values("FV", ascending=False)
log(f"\nP(FAULT, t = 40) = {P:.4f}")
log.tabela(imp.head(15), "Diagnóstico e importâncias — 15 primeiros por FV")
salvar_tabela(imp, "04b_importancias")

rho_fv_cfp, _ = stats.spearmanr(imp.loc[EVENTOS, "FV"], df.loc[EVENTOS, "CFP"])
log(f"\nSpearman(FV, CFP) = {rho_fv_cfp:.3f}")
log(f"RAW: mín = {imp['RAW'].min():.4f}, máx = {imp['RAW'].max():.4f} (1/P = {1 / P:.4f})")
log(f"Birnbaum: mín = {imp['Birnbaum'].min():.4f}, máx = {imp['Birnbaum'].max():.4f}")
log(f"Criticidade = FV (máx. diferença): {(imp['Criticidade'] - imp['FV']).abs().max():.2e}")
log(f"Razão P(Xi|F)/p_i: mín = {imp['Razão P(Xi|F)/p_i'].min():.3f}, máx = {imp['Razão P(Xi|F)/p_i'].max():.3f}")
log(f"Participação dos core factors no diagnóstico: top 7 por P(Xi|F) = {imp.index[:7].tolist()}")

fig, axs = plt.subplots(1, 3, figsize=(16, 4.6), gridspec_kw={"width_ratios": [1.1, 1.2, 1]})
t_ = np.linspace(0, T_MISSAO, 81)
cores_r = {"E1": "#4C72B0", "E2": "#DD8452", "E3": "#55A868", "E4": "#C44E52"}
nomes_r = {"E1": "E1 H2 bubble formation", "E2": "E2 H-induced cracking",
           "E3": "E3 Stress-dominated", "E4": "E4 Cyclic/thermal"}
for r, xs in [("E1", ESTRUTURA["E1"]), ("E2", ESTRUTURA["E5"] + ESTRUTURA["E10"] + ESTRUTURA["E11"]),
              ("E3", ESTRUTURA["E7"] + ESTRUTURA["E8"]), ("E4", ESTRUTURA["E9"])]:
    Lr = sum(lam[x] for x in xs)
    axs[0].plot(t_, 1 - np.exp(-Lr * t_), color=cores_r[r], lw=1.8, label=nomes_r[r])
axs[0].plot(t_, 1 - np.exp(-sum(lam.values()) * t_), "k-", lw=2.4, label="FAULT (top event)")
axs[0].set_xlabel("t (years)"); axs[0].set_ylabel("P(failure)")
axs[0].set_title("(a) Predictive inference"); axs[0].legend(fontsize=7.5)
top = imp.sort_values("P(Xi|FAULT)").tail(15)
axs[1].barh(top.index, top["P(Xi|FAULT)"], color=[COR_CORE if x in CORE else COR_OUTROS for x in top.index],
            label="Posterior P(Xi | FAULT)")
axs[1].scatter(top["p_i"], top.index, color="#333", s=14, zorder=3, label="Prior p_i (t = 40 y)")
axs[1].set_title("(b) Diagnostic inference (top 15; blue = core)")
axs[1].legend(fontsize=7.5, loc="lower right")
y = np.arange(4); h = 0.38
axs[2].barh(y - h / 2, diag_ramo["P(Ei) a priori"], h, color="#BBBBBB", label="Prior")
axs[2].barh(y + h / 2, diag_ramo["P(Ei | FAULT)"], h, color="#2F5D8A", label="Given FAULT")
axs[2].set_yticks(y); axs[2].set_yticklabels([nomes_r[r] for r in diag_ramo.index], fontsize=8)
axs[2].invert_yaxis(); axs[2].set_xlabel("P(failure)"); axs[2].legend(fontsize=7.5)
axs[2].set_title("(c) Branch diagnosis (t = 40 y)")
fig.tight_layout()
salvar_fig(fig, "04b_predicao_diagnostico")

fig, ax = plt.subplots(figsize=(13, 4.2))
ordem = imp.index
x = np.arange(len(ordem))
ax.bar(x, imp["FV"], color=[COR_CORE if e in CORE else COR_OUTROS for e in ordem], label="Fussell–Vesely (= criticality)")
ax.set_xticks(x); ax.set_xticklabels(ordem, rotation=90, fontsize=7.5)
ax.set_ylabel("Fussell–Vesely")
ax2 = ax.twinx()
ax2.plot(x, imp["Birnbaum"], "o-", ms=3, color="#B03A2E", label="Birnbaum")
ax2.set_ylabel("Birnbaum", color="#B03A2E"); ax2.grid(False)
ax.set_title(f"Importance measures at t = 40 y (RAW = {imp['RAW'].iloc[0]:.2f} for all events; blue = core factors)")
h1, l1 = ax.get_legend_handles_labels(); h2, l2 = ax2.get_legend_handles_labels()
ax.legend(h1 + h2, l1 + l2, fontsize=8, loc="upper right")
fig.tight_layout()
salvar_fig(fig, "04b_importancias")

registrar(P_fault_40=P, pred_tempo={int(k): v for k, v in pred["FAULT"].items()},
          diag_top=imp["P(Xi|FAULT)"].idxmax(), diag_top_valor=imp["P(Xi|FAULT)"].max(),
          top7_diag=imp.index[:7].tolist(), top5_FV=imp.index[:5].tolist(),
          spearman_FV_CFP=rho_fv_cfp, RAW=imp["RAW"].iloc[0],
          birnbaum_min=imp["Birnbaum"].min(), birnbaum_max=imp["Birnbaum"].max(),
          razao_diag_min=imp["Razão P(Xi|F)/p_i"].min(), razao_diag_max=imp["Razão P(Xi|F)/p_i"].max(),
          diag_ramo=diag_ramo.to_dict(orient="index"),
          diag_modo_top={f"{m}|{e}": v for (m, e), v in top_modo["P(Xi | modo = falha)"].items()})
log.fechar()
