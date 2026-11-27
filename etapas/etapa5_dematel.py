"""Etapa 5 — Causal dependency structure (DEMATEL).

O recálculo do DEMATEL é uma preparação; o foco é o DAG dos core factors como base
para trabalho futuro. O DEMATEL NÃO entra nas probabilidades da BN.
"""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import networkx as nx
import pandas as pd
from scipy import stats

from hebn import dematel as dm
from hebn.config import CENARIO_PRINCIPAL
from hebn.dados import CORE, carregar_eventos, cenarios
from hebn.graficos import desenhar_dag, diagrama_causal
from hebn.importancia import importancias
from hebn.rede import construir_rede, inferencia
from hebn.saida import Log, registrar, salvar_fig, salvar_tabela

log = Log("etapa5_dematel")

# ---- Preparação: recálculo -------------------------------------------------
rho_art, rho_corr = dm.raio_espectral(dm.Z, dm.S_ARTIGO), dm.raio_espectral(dm.Z, dm.S_CORR)
log(f"Maior soma de linha = {dm.Z.sum(1).max():.2f}; maior soma de coluna = {dm.Z.sum(0).max():.2f}")
log(f"s do artigo = {dm.S_ARTIGO:.2f} → raio espectral {rho_art:.4f} (diverge)")
log(f"s corrigido = {dm.S_CORR:.2f} → raio espectral {rho_corr:.4f} (converge)")
log(f"ΣR = {dm.TAB_DEM['R'].sum():.2f} = ΣC = {dm.TAB_DEM['C'].sum():.2f} | artigo: ΣR = "
    f"{dm.TAB9_ARTIGO['R (artigo)'].sum():.2f}, ΣC = {dm.TAB9_ARTIGO['C (artigo)'].sum():.2f}")

zt = pd.DataFrame(dm.Z, index=dm.ORD_D, columns=dm.ORD_D)
zt["Soma da linha"] = zt.sum(1)
salvar_tabela(zt, "05_matriz_direta_Z")
comp = pd.concat([dm.TAB_DEM.add_suffix(" (recalc.)"), dm.TAB9_ARTIGO], axis=1)
comp["Papel (recalc.)"] = ["causa" if v > 0 else "efeito" for v in dm.TAB_DEM["R−C"]]
comp["Papel (artigo)"] = ["causa" if v > 0 else "efeito" for v in dm.TAB9_ARTIGO["R−C (artigo)"]]
comp = comp.sort_values("R+C (recalc.)", ascending=False)
log.tabela(comp, "DEMATEL: recalculado × Tabela 9 do artigo", casas=2)
salvar_tabela(comp, "05_dematel_indicadores")
salvar_tabela(pd.DataFrame(dm.T_MAT, index=dm.ORD_D, columns=dm.ORD_D), "05_matriz_total_T")
salvar_fig(diagrama_causal(dm.TAB_DEM, dm.TAB9_ARTIGO), "05_diagrama_causal")

# ---- DAG ---------------------------------------------------------------------
log("\nOrientação dos pares recíprocos da Tabela 10 (regra: arco sai do maior R−C recalculado):")
dm.orientar(dm.TAB_DEM["R−C"].to_dict(), log=log)
log("Com os R−C do artigo, a regra removeria:", [f"{a}→{b}" for a, b in dm.ARCOS_REMOVIDOS_ARTIGO])
G = nx.DiGraph(dm.ARCOS)
log("Arcos mantidos:", [f"{a}→{b}" for a, b in dm.ARCOS], "| acíclico:", nx.is_directed_acyclic_graph(G))
log("Ordem topológica:", dm.ORDEM_DEP)

arcos = pd.DataFrame([{"Pai": a, "Filho": b, "t̂ (influência normalizada)": dm.T_HAT[(a, b)],
                       "Cadeias (Tabela 10)": ", ".join(k.split()[0] for k, cam in dm.CAMINHOS.items()
                                                       if any(cam[i:i + 2] == [a, b] for i in range(2)))}
                      for a, b in dm.ARCOS]).set_index(["Pai", "Filho"])
log.tabela(arcos, "Arcos do DAG")
salvar_tabela(arcos, "05_dag_arcos")

camada = {}
for n in nx.topological_sort(G):
    pr = list(G.predecessors(n))
    camada[n] = 0 if not pr else 1 + max(camada[p] for p in pr)
nos = pd.DataFrame({
    "Pais": {n: ", ".join(G.predecessors(n)) or "-" for n in G},
    "Filhos": {n: ", ".join(G.successors(n)) or "-" for n in G},
    "Ancestrais": {n: ", ".join(sorted(nx.ancestors(G, n))) or "-" for n in G},
    "Descendentes": {n: ", ".join(sorted(nx.descendants(G, n))) or "-" for n in G},
    "Camada": camada,
    "Papel no DAG": {n: "causa-raiz" if G.in_degree(n) == 0 else
                     ("efeito terminal" if G.out_degree(n) == 0 else "intermediário") for n in G},
    "R−C (recalc.)": dm.TAB_DEM["R−C"].reindex(list(G)),
    "Parâmetros CPT completa (2^k)": {n: 2 ** G.in_degree(n) for n in G},
    "Parâmetros Noisy-OR (k+1)": {n: G.in_degree(n) + 1 for n in G},
}).loc[dm.ORDEM_DEP]
isolados = [x for x in CORE if x not in G]
log.tabela(nos, "Nós do DAG")
log("Core factors fora do DAG (sem arcos na Tabela 10):", isolados)
salvar_tabela(nos, "05_dag_nos")

rot = {"X2": "X2\nH2 conc.", "X9": "X9\nH2S", "X28": "X28\nCorrosion\nstress", "X29": "X29\nWeld\ndefects",
       "X31": "X31\nResidual\nstress", "X35": "X35\nPressure\nfluct."}
salvar_fig(desenhar_dag(dm.ARCOS, dm.T_HAT, removidos=dm.ARCOS_REMOVIDOS, rotulos=rot), "05_dag_core_factors")

# ---- DEMATEL × importância probabilística --------------------------------------
FP = cenarios()[CENARIO_PRINCIPAL]
imp, _ = importancias(inferencia(construir_rede(FP)), FP)
df = carregar_eventos()
cmp = pd.DataFrame({"CFP": df.loc[CORE, "CFP"],
                    "Rank FV (35 eventos)": imp["FV"].rank(ascending=False, method="min").loc[CORE].astype(int),
                    "P(Xi|FAULT)": imp.loc[CORE, "P(Xi|FAULT)"],
                    "R+C (recalc.)": dm.TAB_DEM["R+C"], "Rank R+C": dm.TAB_DEM["R+C"].rank(ascending=False).astype(int),
                    "R−C (recalc.)": dm.TAB_DEM["R−C"],
                    "Papel DEMATEL": ["causa" if v > 0 else "efeito" for v in dm.TAB_DEM["R−C"].loc[CORE]],
                    "Papel no DAG": nos["Papel no DAG"].reindex(CORE).fillna("fora do DAG")}).sort_values("Rank FV (35 eventos)")
rho_c, p_c = stats.spearmanr(cmp["P(Xi|FAULT)"], cmp["R+C (recalc.)"])
log.tabela(cmp, "Core factors: importância probabilística × DEMATEL")
log(f"Spearman(P(Xi|FAULT), R+C recalculado) = {rho_c:.3f} (p = {p_c:.2f})")
salvar_tabela(cmp, "05_core_probabilidade_vs_dematel")

registrar(raio_espectral_artigo=rho_art, raio_espectral_corr=rho_corr, s_corr=dm.S_CORR,
          soma_R=dm.TAB_DEM["R"].sum(), soma_R_artigo=dm.TAB9_ARTIGO["R (artigo)"].sum(),
          soma_C_artigo=dm.TAB9_ARTIGO["C (artigo)"].sum(),
          arcos=[f"{a}→{b}" for a, b in dm.ARCOS], arcos_removidos=[f"{a}→{b}" for a, b in dm.ARCOS_REMOVIDOS],
          arcos_removidos_artigo=[f"{a}→{b}" for a, b in dm.ARCOS_REMOVIDOS_ARTIGO],
          ordem_topologica=dm.ORDEM_DEP, raizes=[n for n in G if G.in_degree(n) == 0],
          terminais=[n for n in G if G.out_degree(n) == 0], fora_dag=isolados,
          spearman_diag_centralidade=rho_c, spearman_diag_centralidade_p=p_c)
log.fechar()
