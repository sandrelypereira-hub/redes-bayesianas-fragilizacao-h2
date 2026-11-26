"""Etapa 1 — Mapeamento árvore de falhas → Rede Bayesiana e validação."""
import sys
from pathlib import Path
sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "src"))

import numpy as np
import pandas as pd

from hebn.config import CENARIO_PRINCIPAL
from hebn.dados import EVENTOS, cenarios
from hebn.graficos import desenhar_rede
from hebn.rede import DESC_INTERM, ESTRUTURA, construir_rede, inferencia, p_falha
from hebn.saida import Log, registrar, salvar_fig, salvar_tabela

log = Log("etapa1_rede")
FP = cenarios()[CENARIO_PRINCIPAL]

modelo_ind = construir_rede(FP)
inf_ind = inferencia(modelo_ind)
p_bn = p_falha(inf_ind, "FAULT")
p_analitico = 1 - np.prod(1 - np.array([FP[x] for x in EVENTOS]))
log(f"Cenário {CENARIO_PRINCIPAL} | Nós: {modelo_ind.number_of_nodes()} | "
    f"Arestas: {modelo_ind.number_of_edges()}")
log(f"P(FAULT) BN        = {p_bn:.6f}")
log(f"P(FAULT) analítico = {p_analitico:.6f}")
ok = abs(p_bn - p_analitico) < 1e-9
log("Validação:", "OK" if ok else "FALHOU")

marg = pd.DataFrame({"Descrição": DESC_INTERM,
                     "P(falha)": {n: p_falha(inf_ind, n) for n in ESTRUTURA}})
log.tabela(marg, "Marginais dos nós intermediários (t = 40 anos)")
salvar_tabela(marg, "01_marginais_intermediarios")

salvar_fig(desenhar_rede(modelo_ind), "01_estrutura_BN")

registrar(n_nos=modelo_ind.number_of_nodes(), n_arestas=modelo_ind.number_of_edges(),
          pfault_bn=p_bn, validacao_etapa1=bool(ok),
          marginais_interm={k: float(v) for k, v in marg["P(falha)"].items()})
log.fechar()
