"""Etapa 6 — Robustez: cenário A × B, força das dependências (κ), Noisy-OR em FAULT."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd

from hebn.config import CENARIO_PRINCIPAL, FRACAO_KAPPA, T_MISSAO
from hebn.dados import CORE, cenarios
from hebn.dependente import preparar_modelo
from hebn.importancia import importancias
from hebn.mitigacao import FATOR_MIT, aplicar
from hebn.rede import construir_rede, inferencia, p_falha
from hebn.saida import Log, registrar, salvar_tabela

log = Log("etapa6_robustez")

# 6.1 — Cenário A × B
linhas = {}
for c, fp in cenarios().items():
    Mc = preparar_modelo(c, FRACAO_KAPPA)
    top_fv = (importancias(inferencia(construir_rede(fp)), fp)[0]["FV"]
              .sort_values(ascending=False).index[:5].tolist())
    li, lo = aplicar(Mc, CORE)
    m_dep = Mc.mttf()
    linhas[f"Cenário {c}"] = {"P(FAULT,40)": 1 - Mc.R_t(40, dependente=False),
                              "MTTF ind": Mc.mttf(dependente=False), "MTTF dep": m_dep,
                              "ΔMTTF abrangente dep": Mc.mttf(lam_ind=li, lam_intr=lo) - m_dep,
                              "Top 5 FV": ", ".join(top_fv)}
tab_ab = pd.DataFrame(linhas)
log("Cenário A × B")
log(tab_ab.to_string())
tab_ab.to_csv(Path(__file__).resolve().parents[1] / "resultados" / "tabelas" / "06_cenario_A_vs_B.csv",
              encoding="utf-8-sig")

# 6.2 — Sensibilidade a κ (causa-raiz analisada: X2)
M = preparar_modelo(CENARIO_PRINCIPAL, FRACAO_KAPPA)
linhas = []
for fr in [0.25, 0.50, 0.75, 1.00]:
    Mk = preparar_modelo(CENARIO_PRINCIPAL, fr)
    inf_k = inferencia(Mk.rede_dependente())
    li, lo = aplicar(Mk, ["X2"])
    m_base = Mk.mttf()
    linhas.append({"κ / κ_max": fr, "κ": Mk.kappa, "R(40)": Mk.R_t(40), "MTTF": m_base,
                   "P(X28|X2=falha)": p_falha(inf_k, "X28", {"X2": "falha"}),
                   "P(X31|X28=falha)": p_falha(inf_k, "X31", {"X28": "falha"}),
                   "ΔMTTF mitigando X2 (%)": 100 * (Mk.mttf(lam_ind=li, lam_intr=lo) - m_base) / m_base})
sens = pd.DataFrame(linhas).set_index("κ / κ_max")
li, _ = aplicar(M, ["X2"])
ref_ind = 100 * (M.mttf(lam_ind=li, dependente=False) - M.mttf(dependente=False)) / M.mttf(dependente=False)
log.tabela(sens, "Sensibilidade à força das dependências (κ)")
log(f"Referência independente: P(X28) = {M.fp['X28']:.4f}, P(X31) = {M.fp['X31']:.4f}, "
    f"ΔMTTF mitigando X2 = {ref_ind:.3f}%")
salvar_tabela(sens, "06_sensibilidade_kappa")

# 6.3 — FAULT: OR × Noisy-OR
linhas = []
for q in [1.0, 0.9, 0.8, 0.6]:
    pf = p_falha(inferencia(construir_rede(M.fp, q_fault=None if q == 1.0 else q)), "FAULT")
    linhas.append({"q (FAULT)": q, "P(FAULT,40)": pf, "λ_sistema equivalente": -np.log(1 - pf) / T_MISSAO,
                   "MTTF equivalente (anos)": T_MISSAO / -np.log(1 - pf)})
noisy = pd.DataFrame(linhas).set_index("q (FAULT)")
log.tabela(noisy, "Porta FAULT: OR determinística × Noisy-OR")
salvar_tabela(noisy, "06_noisy_or_fault")

registrar(robustez_AB={col: {lin: (v if isinstance(v, str) else float(v)) for lin, v in tab_ab[col].items()}
                       for col in tab_ab.columns},
          sens_kappa={str(k): {kk: float(vv) for kk, vv in r.items()} for k, r in sens.iterrows()},
          dMTTF_X2_ind_pct=ref_ind,
          noisy_or={str(k): float(r["P(FAULT,40)"]) for k, r in noisy.iterrows()})
log.fechar()
