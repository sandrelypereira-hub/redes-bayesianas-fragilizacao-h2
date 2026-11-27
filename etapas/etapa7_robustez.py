"""Etapa 7 — Robustness.

7.1 Cenário de entrada A × B
7.2 Tempo de missão adotado (T)
7.3 Porta FAULT: OR determinística × Noisy-OR
7.4 Incerteza nos fatores de mitigação (Monte Carlo)
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
from scipy import stats

from hebn.config import CENARIO_PRINCIPAL, N_MONTE_CARLO, Q_FAULT, SEMENTE, T_MISSAO, T_SENSIBILIDADE
from hebn.dados import CORE, EVENTOS, cenarios
from hebn.importancia import importancias
from hebn.mitigacao import CENARIOS_MIT, FATOR_MIT, NOMES_MIT, NOMES_MIT_EN, aplicar_ind
from hebn.rede import construir_rede, inferencia, p_falha
from hebn.saida import Log, registrar, salvar_fig, salvar_tabela
from hebn.temporal import R_ind, b10_ind, mttf_ind, taxas

log = Log("etapa7_robustez")
CEN = cenarios()

# ---- 7.1 Cenário A × B ---------------------------------------------------------
fv, lin = {}, {}
for c, fp in CEN.items():
    lam = taxas(fp)
    imp, P = importancias(inferencia(construir_rede(fp)), fp)
    fv[c] = imp["FV"]
    top7 = imp["FV"].sort_values(ascending=False).index[:7]
    ind = {x: 100 * (mttf_ind(aplicar_ind(lam, [x])) / mttf_ind(lam) - 1) for x in CORE}
    lin[f"Cenário {c}"] = {
        "P(FAULT, 40)": P, "MTTF (anos)": mttf_ind(lam), "B10 (anos)": b10_ind(lam),
        "Top 5 FV": ", ".join(top7[:5]), "Core factors no top 7 FV": len(set(top7) & set(CORE)),
        "Participação dos core em Λ (%)": 100 * sum(lam[x] for x in CORE) / sum(lam.values()),
        "Melhor medida individual": max(ind, key=ind.get),
        "ΔMTTF abrangente (%)": 100 * (mttf_ind(aplicar_ind(lam, CORE)) / mttf_ind(lam) - 1)}
ab = pd.DataFrame(lin)
rho_ab, _ = stats.spearmanr(fv["A"].loc[EVENTOS], fv["B"].loc[EVENTOS])
log("7.1 Cenário A × B"); log(ab.to_string())
log(f"Spearman entre as ordens de FV dos cenários A e B: {rho_ab:.3f}")
salvar_tabela(ab, "07_cenario_A_vs_B")

# ---- 7.2 Tempo de missão --------------------------------------------------------
FP = CEN[CENARIO_PRINCIPAL]
lam40 = taxas(FP)
lin = []
for T in T_SENSIBILIDADE:
    lam = taxas(FP, T)
    lin.append({"T adotado (anos)": T, "Λ (1/ano)": sum(lam.values()), "MTTF (anos)": mttf_ind(lam),
                "B10 (anos)": b10_ind(lam), "R(40 anos)": float(R_ind(40, lam)),
                "MTTF / T": mttf_ind(lam) / T,
                "ΔMTTF abrangente (%)": 100 * (mttf_ind(aplicar_ind(lam, CORE)) / mttf_ind(lam) - 1)})
tm = pd.DataFrame(lin).set_index("T adotado (anos)")
log.tabela(tm, "7.2 Sensibilidade ao tempo de missão adotado")
salvar_tabela(tm, "07_tempo_missao")

# ---- 7.3 Porta FAULT -------------------------------------------------------------
lin, curvas = [], {}
fv1 = None
for q in Q_FAULT:
    inf_q = inferencia(construir_rede(FP, q_fault=None if q == 1.0 else q))
    pf = p_falha(inf_q, "FAULT")
    fv_q = importancias(inf_q, FP)[0]["FV"]
    fv1 = fv_q if q == 1.0 else fv1
    lin.append({"q (FAULT)": q, "P(FAULT, 40)": pf, "R(40)": 1 - pf,
                "MTTF equivalente (anos)": T_MISSAO / -np.log(1 - pf),
                "Spearman FV vs q = 1": stats.spearmanr(fv_q, fv1)[0]})
nq = pd.DataFrame(lin).set_index("q (FAULT)")
log.tabela(nq, "7.3 Porta FAULT: OR × Noisy-OR")
salvar_tabela(nq, "07_porta_fault")

# R(t) para cada q (avaliação exata em pontos de t; ramos E1..E4 independentes)
from hebn.rede import ESTRUTURA
ramos = [ESTRUTURA["E1"], ESTRUTURA["E5"] + ESTRUTURA["E10"] + ESTRUTURA["E11"],
         ESTRUTURA["E7"] + ESTRUTURA["E8"], ESTRUTURA["E9"]]
t_ = np.linspace(0, 80, 161)
for q in Q_FAULT:
    pr = [1 - np.exp(-sum(lam40[x] for x in r) * t_) for r in ramos]
    curvas[q] = np.prod([1 - q * p for p in pr], axis=0)

# ---- 7.4 Monte Carlo nos fatores de mitigação --------------------------------------
rng = np.random.default_rng(SEMENTE)
L0 = sum(lam40.values())
amostras = {x: rng.uniform(0.5 * f, min(1.5 * f, 0.95), N_MONTE_CARLO) for x, f in FATOR_MIT.items()}
dm = pd.DataFrame({x: 100 * (L0 / (L0 - lam40[x] * (1 - amostras[x])) - 1) for x in CORE})
abr = 100 * (L0 / (L0 - sum(lam40[x] * (1 - amostras[x]) for x in CORE)) - 1)
melhor = dm.idxmax(axis=1).value_counts(normalize=True).reindex(CORE).fillna(0) * 100
mc = pd.DataFrame({"Medida": NOMES_MIT, "Fator nominal": FATOR_MIT,
                   "Faixa amostrada": {x: f"{0.5 * f:.3f}–{min(1.5 * f, 0.95):.3f}" for x, f in FATOR_MIT.items()},
                   "ΔMTTF mediana (%)": dm.median(), "P5 (%)": dm.quantile(0.05), "P95 (%)": dm.quantile(0.95),
                   "Prob. de ser a melhor (%)": melhor}).sort_values("ΔMTTF mediana (%)", ascending=False)
mc.loc["Abrangente"] = ["7 core factors", np.nan, "-", np.median(abr), np.quantile(abr, 0.05),
                        np.quantile(abr, 0.95), np.nan]
log.tabela(mc, f"7.4 Monte Carlo nos fatores de mitigação (N = {N_MONTE_CARLO})", casas=2)
salvar_tabela(mc, "07_monte_carlo_mitigacao")

fig, axs = plt.subplots(1, 3, figsize=(17, 4.6), gridspec_kw={"width_ratios": [1, 1, 1.25]})
for q, ls in zip(Q_FAULT, ["-", "--", "-.", ":"]):
    axs[0].plot(t_, curvas[q], ls, lw=1.8, label=f"q = {q:.1f}" + (" (OR gate)" if q == 1.0 else ""))
axs[0].axvline(T_MISSAO, color="gray", ls="--", lw=0.8)
axs[0].set_xlabel("t (years)"); axs[0].set_ylabel("R(t)"); axs[0].legend(fontsize=8)
axs[0].set_title("(a) FAULT gate: OR vs Noisy-OR")
axs[1].plot(tm.index, tm["MTTF (anos)"], "o-", label="MTTF")
axs[1].plot(tm.index, tm["B10 (anos)"], "s-", label="B10")
axs[1].axvline(T_MISSAO, color="gray", ls="--", lw=0.8)
axs[1].set_xlabel("Adopted mission time T (years)"); axs[1].set_ylabel("Years"); axs[1].legend(fontsize=8)
axs[1].set_title("(b) Sensitivity to the adopted mission time")
ordem = mc.index[:-1]
axs[2].boxplot([dm[x] for x in ordem], vert=False, whis=(5, 95), showfliers=False)
axs[2].set_yticks(range(1, len(ordem) + 1))
axs[2].set_yticklabels([f"{NOMES_MIT_EN[x]} ({x})" for x in ordem])
axs[2].invert_yaxis(); axs[2].tick_params(axis="y", labelsize=8)
axs[2].set_xlabel("MTTF gain (%) — 5th–95th percentile whiskers")
axs[2].set_title(f"(c) Uncertainty in mitigation factors (N = {N_MONTE_CARLO})")
fig.tight_layout()
salvar_fig(fig, "07_robustez")

registrar(rob_AB=ab.to_dict(), spearman_FV_AB=rho_ab, rob_T=tm.to_dict(orient="index"),
          rob_q=nq.to_dict(orient="index"), mc_melhor=melhor.to_dict(),
          mc_abr=[float(np.quantile(abr, 0.05)), float(np.median(abr)), float(np.quantile(abr, 0.95))])
log.fechar()
