"""Etapa 5 — Cenários de mitigação (individuais, por cadeia e abrangente) nos dois modelos."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from hebn.config import CENARIO_PRINCIPAL, FRACAO_KAPPA, T_MISSAO
from hebn.dados import CORE
from hebn.dependente import preparar_modelo
from hebn.mitigacao import CENARIOS_MIT, FATOR_MIT, NOMES_MIT, aplicar
from hebn.saida import Log, registrar, salvar_fig, salvar_tabela

log = Log("etapa5_mitigacao")
M = preparar_modelo(CENARIO_PRINCIPAL, FRACAO_KAPPA)

salvar_tabela(pd.DataFrame({"Medida": NOMES_MIT, "Fator da taxa": FATOR_MIT}), "05_fatores_mitigacao")

base_ind = {"R40": M.R_t(40, dependente=False), "MTTF": M.mttf(dependente=False)}
base_dep = {"R40": M.R_t(40), "MTTF": M.mttf()}
linhas = []
for nome, mit in CENARIOS_MIT.items():
    li, lo = aplicar(M, mit)
    r_i, m_i = M.R_t(40, lam_ind=li, dependente=False), M.mttf(lam_ind=li, dependente=False)
    r_d, m_d = M.R_t(40, lam_ind=li, lam_intr=lo), M.mttf(lam_ind=li, lam_intr=lo)
    linhas.append({"Cenário": nome, "R(40) ind": r_i, "ΔMTTF ind (anos)": m_i - base_ind["MTTF"],
                   "R(40) dep": r_d, "ΔMTTF dep (anos)": m_d - base_dep["MTTF"]})
res = pd.DataFrame(linhas).set_index("Cenário")
res["ΔMTTF ind (%)"] = 100 * res["ΔMTTF ind (anos)"] / base_ind["MTTF"]
res["ΔMTTF dep (%)"] = 100 * res["ΔMTTF dep (anos)"] / base_dep["MTTF"]
res["Dep − Ind (p.p.)"] = res["ΔMTTF dep (%)"] - res["ΔMTTF ind (%)"]
log(f"Base — independente: R(40) = {base_ind['R40']:.4f}, MTTF = {base_ind['MTTF']:.2f} anos")
log(f"Base — dependente:   R(40) = {base_dep['R40']:.4f}, MTTF = {base_dep['MTTF']:.2f} anos")
log.tabela(res, "Resultados da mitigação", casas=3)
salvar_tabela(res, "05_mitigacao")

fig, ax = plt.subplots(figsize=(11, 5.5))
y = np.arange(len(res)); h = 0.4
ax.barh(y - h / 2, res["ΔMTTF ind (%)"], h, label="Independente")
ax.barh(y + h / 2, res["ΔMTTF dep (%)"], h, label="Dependente")
ax.set_yticks(y); ax.set_yticklabels(res.index, fontsize=8); ax.invert_yaxis()
ax.set_xlabel("Ganho relativo de MTTF (%)"); ax.set_title("Mitigação — ganho de MTTF por cenário")
ax.legend(); fig.tight_layout()
salvar_fig(fig, "05_mitigacao_ganho_MTTF")

li, lo = aplicar(M, CORE)
tempos = np.linspace(0, T_MISSAO, 401)
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(tempos, [M.R_t(t, dependente=False) for t in tempos], lw=2, label="Base")
ax.plot(tempos, [M.R_t(t, lam_ind=li, dependente=False) for t in tempos], lw=2, label="Abrangente — independente")
ax.plot(tempos, [M.R_t(t, lam_ind=li, lam_intr=lo) for t in tempos], "--", lw=2, label="Abrangente — dependente")
ax.set_xlabel("t (anos)"); ax.set_ylabel("R(t)"); ax.legend()
ax.set_title("R(t) — base × mitigação abrangente")
salvar_fig(fig, "05_R_t_mitigacao_abrangente")

indiv = res.loc[[k for k in res.index if k.startswith("M —")]]
registrar(MTTF_base_ind=base_ind["MTTF"], MTTF_base_dep=base_dep["MTTF"],
          melhor_indiv_ind=indiv["ΔMTTF ind (anos)"].idxmax(),
          melhor_indiv_dep=indiv["ΔMTTF dep (anos)"].idxmax(),
          melhor_dep_sem_abrangente=res["ΔMTTF dep (anos)"].drop("Abrangente (7 core)").idxmax(),
          dMTTF_abr_ind=res.loc["Abrangente (7 core)", "ΔMTTF ind (anos)"],
          dMTTF_abr_dep=res.loc["Abrangente (7 core)", "ΔMTTF dep (anos)"],
          dMTTF_abr_ind_pct=res.loc["Abrangente (7 core)", "ΔMTTF ind (%)"],
          dMTTF_abr_dep_pct=res.loc["Abrangente (7 core)", "ΔMTTF dep (%)"],
          R40_abr_ind=res.loc["Abrangente (7 core)", "R(40) ind"],
          R40_abr_dep=res.loc["Abrangente (7 core)", "R(40) dep"])
log.fechar()
