"""Etapa 2 — Fault tree → BN: nós binários, portas OR determinísticas e verificação."""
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

log = Log("etapa2_rede")

estrutura = pd.DataFrame({"Descrição": DESC_INTERM,
                          "Porta": "OR",
                          "Entradas": {n: ", ".join(p) for n, p in ESTRUTURA.items()},
                          "Nº de entradas": {n: len(p) for n, p in ESTRUTURA.items()}})
log.tabela(estrutura, "Estrutura da árvore (Fig. 4 do artigo base)")
salvar_tabela(estrutura, "02_estrutura_arvore")

linhas = []
for c, fp in cenarios().items():
    m = construir_rede(fp)
    p_bn = p_falha(inferencia(m), "FAULT")
    p_an = 1 - np.prod([1 - fp[x] for x in EVENTOS])
    linhas.append({"Cenário": c, "Nós": m.number_of_nodes(), "Arcos": m.number_of_edges(),
                   "P(FAULT) BN": p_bn, "P(FAULT) analítico": p_an, "Diferença": abs(p_bn - p_an)})
ver = pd.DataFrame(linhas).set_index("Cenário")
log.tabela(ver, "Verificação da conversão (P(FAULT) da BN × expressão analítica)", casas=8)
salvar_tabela(ver, "02_verificacao_conversao", casas=10)
ok = bool((ver["Diferença"] < 1e-9).all())
log("Verificação:", "OK" if ok else "FALHOU")

m = construir_rede(cenarios()[CENARIO_PRINCIPAL])
salvar_fig(desenhar_rede(m), "02_estrutura_BN")

registrar(n_nos=m.number_of_nodes(), n_arestas=m.number_of_edges(), verificacao_conversao=ok,
          pfault_bn_B=ver.loc["B", "P(FAULT) BN"], dif_max=ver["Diferença"].max())
log.fechar()
