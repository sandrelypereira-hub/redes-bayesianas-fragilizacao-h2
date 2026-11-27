"""EXPLORATÓRIO (trabalho futuro) — Modelo dependente com Noisy-OR calibrado sobre o DAG do DEMATEL.

Não faz parte do pipeline principal do artigo. Usa o DAG da Etapa 5 para quantificar as
dependências: P(Xi | pais) = 1 - (1 - ℓi) Π (1 - κ t̂_ij), com o leak ℓi calibrado para
preservar as marginais FPi em t = 40 anos. Explicação em docs/trabalho_futuro_noisy_or.md.

Saídas em resultados/exploratorio/ (não entram em resultados.xlsx nem na síntese).
Uso:  python etapas/exploratorio/modelo_dependente_noisyor.py
"""
import json
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[2] / "src"))

import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

from hebn import dematel as dm
from hebn.config import CENARIO_PRINCIPAL, FRACAO_KAPPA, RESULTADOS, T_MISSAO
from hebn.dados import CORE, cenarios
from hebn.dependente import kappa_maximo, preparar_modelo
from hebn.graficos import desenhar_rede
from hebn.importancia import importancias
from hebn.rede import inferencia, marginais_basicos, p_falha
from hebn.saida import Log, salvar_fig, salvar_tabela, usar_pasta

PASTA = RESULTADOS / "exploratorio"
usar_pasta(PASTA)


def registrar(**kw):
    """Indicadores do exploratório ficam em resultados/exploratorio/indicadores.json."""
    (PASTA / "indicadores.json").write_text(
        json.dumps({k: (v if isinstance(v, (str, list, dict)) else float(v)) for k, v in kw.items()},
                   indent=2, ensure_ascii=False, default=float), encoding="utf-8")


log = Log("modelo_dependente_noisyor")

# 4.1 — DEMATEL recalculado
log("Somas de linha:", dm.Z.sum(1).round(2), "| máx =", dm.Z.sum(1).max().round(2))
log("Somas de coluna:", dm.Z.sum(0).round(2), "| máx =", dm.Z.sum(0).max().round(2))
log(f"Normalização corrigida: s = {dm.S_CORR:.2f}  (artigo: s = 3,0)")
rho_art, rho_corr = dm.raio_espectral(dm.Z, dm.S_ARTIGO), dm.raio_espectral(dm.Z, dm.S_CORR)
log(f"Raio espectral de Z/s: s = {dm.S_ARTIGO:.2f} → {rho_art:.4f} | s = {dm.S_CORR:.2f} → {rho_corr:.4f}"
    "  (a série só converge se < 1)")
log(f"Recalculado: ΣR = {dm.TAB_DEM['R'].sum():.4f} | ΣC = {dm.TAB_DEM['C'].sum():.4f}  (devem ser iguais)")
log(f"Artigo (Tabela 9): ΣR = {dm.TAB9_ARTIGO['R (artigo)'].sum():.2f} | "
    f"ΣC = {dm.TAB9_ARTIGO['C (artigo)'].sum():.2f}")
tab_dem = pd.concat([dm.TAB_DEM.add_suffix(" (recalc.)"), dm.TAB9_ARTIGO], axis=1).sort_values(
    "R+C (recalc.)", ascending=False)
log.tabela(tab_dem, "DEMATEL recalculado × Tabela 9 do artigo", casas=3)
salvar_tabela(tab_dem, "04_dematel_recalculado")
salvar_tabela(pd.DataFrame(dm.T_MAT, index=dm.ORD_D, columns=dm.ORD_D), "04_dematel_matriz_total")

# 4.2 — Arcos
log("\nRegra aplicada com R−C do artigo (Tabela 9):")
dm.orientar(dm.TAB9_ARTIGO["R−C (artigo)"].to_dict(), log=log)
log("Regra aplicada com R−C recalculado (usado no modelo):")
dm.orientar(dm.TAB_DEM["R−C"].to_dict(), log=log)
if set(dm.ARCOS) != set(dm.ARCOS_ARTIGO):
    log("Atenção: o recálculo do DEMATEL inverte o sentido de pelo menos um par.")
log("Arcos mantidos:", dm.ARCOS)
log("Ordem topológica:", dm.ORDEM_DEP)
salvar_tabela(pd.Series(dm.T_HAT, name="t̂_ij").rename_axis(["pai", "filho"]).to_frame(), "04_arcos_t_hat")

# 4.3 — κ máximo
kmax = {c: kappa_maximo(fp) for c, fp in cenarios().items()}
for c, k in kmax.items():
    log(f"κ_max (cenário {c}) = {k:.4f}")

# 4.4 — Parâmetros do modelo dependente
M = preparar_modelo(CENARIO_PRINCIPAL, FRACAO_KAPPA)
FP = M.fp
log(f"\nκ = {M.kappa:.4f}  ({FRACAO_KAPPA:.0%} de κ_max = {M.kappa_max:.4f})")
par = pd.DataFrame({"pais (q_ij)": {f: str({p: round(float(q), 4) for p, q in M.dep[f].items()}) for f in dm.FILHOS},
                    "FP alvo": {f: FP[f] for f in dm.FILHOS},
                    "leak ℓ(40)": {f: M.leak40[f] for f in dm.FILHOS},
                    "fração intrínseca": {f: M.leak40[f] / FP[f] for f in dm.FILHOS}})
log.tabela(par, "Parâmetros do modelo dependente")
salvar_tabela(par, "04_parametros_dependente")

modelo_dep = M.rede_dependente()
inf_dep = inferencia(modelo_dep)
marg_dep = marginais_basicos(inf_dep)
log("\nVerificação: marginais dos nós dependentes em t = 40 (devem ser = FP)")
for n in dm.NOS_DEP:
    log(f"  {n}: BN = {marg_dep[n]:.5f} | FP = {FP[n]:.5f}")
salvar_fig(desenhar_rede(modelo_dep, dep_arcs=dm.ARCOS), "04_estrutura_BN_dependente")

# 4.5 — R(t), MTTF, B10
for t in [10, 40]:
    r_bn = 1 - p_falha(inferencia(M.rede_dependente(t)), "FAULT")
    log(f"t = {t:>2} | R exato = {M.R_t(t):.6f} | R BN = {r_bn:.6f}")
res = pd.DataFrame({
    "Independente": {"R(40)": M.R_t(40, dependente=False), "MTTF": M.mttf(dependente=False),
                     "B10": M.b10(dependente=False)},
    "Dependente": {"R(40)": M.R_t(40), "MTTF": M.mttf(), "B10": M.b10()}})
log.tabela(res, "Independente × dependente")
salvar_tabela(res, "04_independente_vs_dependente")

tempos = np.linspace(0, T_MISSAO, 401)
fig, ax = plt.subplots(figsize=(9, 4.5))
ax.plot(tempos, [M.R_t(t, dependente=False) for t in tempos], lw=2, label="Independente")
ax.plot(tempos, [M.R_t(t) for t in tempos], "--", lw=2, label="Dependente (DEMATEL)")
ax.set_xlabel("t (anos)"); ax.set_ylabel("R(t)")
ax.set_title(f"R(t) — cenário {CENARIO_PRINCIPAL}"); ax.legend()
salvar_fig(fig, "04_R_t_independente_vs_dependente")

# 4.6 — Inferência condicional
inf_ind = inferencia(M.rede_independente())
imp_ind, _ = importancias(inf_ind, FP)
imp_dep, P_dep = importancias(inf_dep, marg_dep)
salvar_tabela(imp_dep, "04_importancias_dependente")
comp_imp = pd.DataFrame({
    "P(Xi|F) ind": imp_ind["P(Xi|FAULT)"], "P(Xi|F) dep": imp_dep["P(Xi|FAULT)"],
    "RAW ind": imp_ind["RAW"], "RAW dep": imp_dep["RAW"],
    "Birnbaum ind": imp_ind["Birnbaum"], "Birnbaum dep": imp_dep["Birnbaum"]}).loc[CORE]
log.tabela(comp_imp, "Core factors: independente × dependente")
salvar_tabela(comp_imp, "04_core_ind_vs_dep")

prop = pd.DataFrame(index=dm.NOS_DEP, columns=dm.NOS_DEP, dtype=float)
for i in dm.NOS_DEP:
    for j in dm.NOS_DEP:
        prop.loc[i, j] = p_falha(inf_dep, j, {i: "falha"}) if i != j else np.nan
log.tabela(prop, "P(coluna = falha | linha = falha) — modelo dependente, t = 40")
salvar_tabela(prop, "04_propagacao_condicional")

fig, ax = plt.subplots(figsize=(6.5, 5.2))
razao = prop.div(pd.Series(FP)[dm.NOS_DEP], axis=1)
im = ax.imshow(razao.values.astype(float), cmap="Blues")
ax.set_xticks(range(len(dm.NOS_DEP))); ax.set_xticklabels(dm.NOS_DEP)
ax.set_yticks(range(len(dm.NOS_DEP))); ax.set_yticklabels(dm.NOS_DEP)
for a in range(len(dm.NOS_DEP)):
    for b in range(len(dm.NOS_DEP)):
        v = razao.values[a, b]
        if not np.isnan(v):
            ax.text(b, a, f"{v:.2f}", ha="center", va="center", fontsize=8)
ax.set_xlabel("efeito (coluna)"); ax.set_ylabel("evidência: linha = falha"); ax.grid(False)
ax.set_title("Aumento relativo P(coluna|linha) / P(coluna)")
fig.colorbar(im, ax=ax, shrink=0.8)
salvar_fig(fig, "04_propagacao_condicional")

linhas = []
for nome, cam in dm.CAMINHOS.items():
    a, z = cam[0], cam[-1]
    pz, pz_a = p_falha(inf_dep, z), p_falha(inf_dep, z, {a: "falha"})
    linhas.append({"Caminho": nome, "início": a, "fim": z, "P(fim)": pz, "P(fim|início=falha)": pz_a,
                   "razão": pz_a / pz})
cam = pd.DataFrame(linhas).set_index("Caminho")
log.tabela(cam, "Caminhos críticos (Tabela 10)")
salvar_tabela(cam, "04_caminhos_criticos")

registrar(kappa_max_A=kmax["A"], kappa_max_B=kmax["B"], kappa=M.kappa,
          s_corr=dm.S_CORR, raio_espectral_artigo=rho_art, raio_espectral_corr=rho_corr, arcos=[f"{a}→{b}" for a, b in dm.ARCOS],
          arcos_removidos=[f"{a}→{b}" for a, b in dm.ARCOS_REMOVIDOS],
          arcos_removidos_artigo=[f"{a}→{b}" for a, b in dm.ARCOS_REMOVIDOS_ARTIGO],
          R40_dep=res.loc["R(40)", "Dependente"], MTTF_dep=res.loc["MTTF", "Dependente"],
          B10_dep=res.loc["B10", "Dependente"],
          rc_recalc={k: float(v) for k, v in dm.TAB_DEM["R−C"].items()},
          rmaisc_recalc={k: float(v) for k, v in dm.TAB_DEM["R+C"].items()},
          caminhos={k: {"P": float(r["P(fim)"]), "P_cond": float(r["P(fim|início=falha)"])}
                    for k, r in cam.iterrows()})
log.fechar()
