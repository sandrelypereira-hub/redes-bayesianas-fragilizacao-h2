"""Etapa 6 — Mitigation: redução da taxa dos core factors (modelo independente)."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from hebn.config import CENARIO_PRINCIPAL, T_MISSAO
from hebn.dados import CORE, cenarios
from hebn.mitigacao import CENARIOS_MIT, FATOR_MIT, NOMES_MIT, aplicar_ind
from hebn.saida import Log, registrar, salvar_fig, salvar_tabela
from hebn.temporal import R_ind, b10_ind, mttf_ind, taxas

log = Log("etapa6_mitigacao")
lam = taxas(cenarios()[CENARIO_PRINCIPAL])
L0 = sum(lam.values())

fat = pd.DataFrame({"Medida": NOMES_MIT, "Fator na taxa": FATOR_MIT,
                    "λ base (1/ano)": {x: lam[x] for x in CORE},
                    "Redução de Λ (1/ano)": {x: lam[x] * (1 - FATOR_MIT[x]) for x in CORE}})
fat["Redução de Λ (%)"] = 100 * fat["Redução de Λ (1/ano)"] / L0
log.tabela(fat, "Fatores de mitigação (hipótese) e redução da taxa do sistema", casas=5)
salvar_tabela(fat, "06_fatores_mitigacao", casas=8)

base = {"R(40)": float(R_ind(T_MISSAO, lam)), "MTTF": mttf_ind(lam), "B10": b10_ind(lam)}
linhas = []
for nome, (mit, _) in CENARIOS_MIT.items():
    li = aplicar_ind(lam, mit)
    linhas.append({"Cenário": nome, "Eventos": ", ".join(mit), "Λ (1/ano)": sum(li.values()),
                   "R(40)": float(R_ind(T_MISSAO, li)), "MTTF (anos)": mttf_ind(li), "B10 (anos)": b10_ind(li)})
res = pd.DataFrame(linhas).set_index("Cenário")
res["ΔR(40)"] = res["R(40)"] - base["R(40)"]
res["ΔMTTF (anos)"] = res["MTTF (anos)"] - base["MTTF"]
res["ΔMTTF (%)"] = 100 * res["ΔMTTF (anos)"] / base["MTTF"]
res["ΔB10 (anos)"] = res["B10 (anos)"] - base["B10"]
log(f"Base: R(40) = {base['R(40)']:.4f} | MTTF = {base['MTTF']:.2f} anos | B10 = {base['B10']:.2f} anos")
log.tabela(res.drop(columns="Eventos"), "Resultados por cenário", casas=3)
salvar_tabela(res, "06_mitigacao")

# Medidas restantes após a mitigação abrangente: o que passa a dominar
li = aplicar_ind(lam, CORE)
resto = pd.Series(li).sort_values(ascending=False)
share_core_pos = 100 * sum(li[x] for x in CORE) / sum(li.values())
log(f"\nApós a mitigação abrangente: participação dos core factors em Λ = {share_core_pos:.1f}% "
    f"(antes: {100 * sum(lam[x] for x in CORE) / L0:.1f}%)")
log("Maiores taxas remanescentes:", [f"{k} ({100 * v / sum(li.values()):.1f}%)" for k, v in resto.head(6).items()])

rot = {k: v[1] for k, v in CENARIOS_MIT.items()}
fig, axs = plt.subplots(1, 2, figsize=(14, 5.2), gridspec_kw={"width_ratios": [1.25, 1]})
y = np.arange(len(res))
cores = ["#9DB4CC"] * 7 + ["#5B84B1"] * 4 + ["#2F5D8A"]
axs[0].barh(y, res["ΔMTTF (%)"], color=cores)
for i, (v, b) in enumerate(zip(res["ΔMTTF (%)"], res["ΔB10 (anos)"])):
    axs[0].text(v + 0.6, i, f"+{v:.1f}% (B10 +{b:.1f} y)", va="center", fontsize=7.5)
axs[0].set_yticks(y); axs[0].set_yticklabels([rot[k] for k in res.index], fontsize=8.5); axs[0].invert_yaxis()
axs[0].set_xlabel("MTTF gain relative to baseline (%)"); axs[0].set_xlim(0, res["ΔMTTF (%)"].max() * 1.3)
axs[0].set_title("(a) Mitigation scenarios (independent BN, scenario B)")
t = np.linspace(0, 80, 401)
axs[1].plot(t, R_ind(t, lam), "k-", lw=2, label=f"Baseline (MTTF = {base['MTTF']:.1f} y)")
for k, ls in [("Cadeia C4 fadiga dinâmica", "--"), ("M — Alívio de tensões pós-solda (X31)", ":")]:
    li_k = aplicar_ind(lam, CENARIOS_MIT[k][0])
    axs[1].plot(t, R_ind(t, li_k), ls, lw=1.8, label=f"{rot[k]} (MTTF = {mttf_ind(li_k):.1f} y)")
axs[1].plot(t, R_ind(t, li), "-", color="#2F5D8A", lw=2, label=f"Comprehensive (MTTF = {mttf_ind(li):.1f} y)")
axs[1].axvline(T_MISSAO, color="gray", ls="--", lw=0.8); axs[1].axhline(0.9, color="gray", ls=":", lw=0.8)
axs[1].set_xlabel("t (years)"); axs[1].set_ylabel("R(t)"); axs[1].legend(fontsize=7.5)
axs[1].set_title("(b) Reliability under selected scenarios")
fig.tight_layout()
salvar_fig(fig, "06_mitigacao")

ind = res.loc[[k for k in res.index if k.startswith("M —")]]
cad = res.loc[[k for k in res.index if k.startswith("Cadeia")]]
registrar(mit_base=base, mit_melhor_indiv=ind["ΔMTTF (%)"].idxmax(), mit_melhor_indiv_pct=ind["ΔMTTF (%)"].max(),
          mit_pior_indiv=ind["ΔMTTF (%)"].idxmin(), mit_pior_indiv_pct=ind["ΔMTTF (%)"].min(),
          mit_melhor_cadeia=cad["ΔMTTF (%)"].idxmax(), mit_melhor_cadeia_pct=cad["ΔMTTF (%)"].max(),
          mit_abr_pct=res.loc["Abrangente (7 core)", "ΔMTTF (%)"],
          mit_abr_anos=res.loc["Abrangente (7 core)", "ΔMTTF (anos)"],
          mit_abr_R40=res.loc["Abrangente (7 core)", "R(40)"], mit_abr_B10=res.loc["Abrangente (7 core)", "B10 (anos)"],
          share_core_pos=share_core_pos, top_remanescentes=resto.head(6).index.tolist())
log.fechar()
