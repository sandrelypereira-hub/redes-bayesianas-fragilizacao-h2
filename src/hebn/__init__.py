"""hebn — Rede Bayesiana para fragilização por hidrogênio (HE) em tanques de H2.

Base: Zhang et al. (2026), Journal of Energy Storage 144, 119742 (FFTA–DEMATEL).

Módulos
-------
config       constantes globais (tempo de missão, estados, caminhos de saída)
dados        Tabela 4 do artigo, função de Onisawa, cenários A e B
rede         estrutura da árvore de falhas e construção da BN (pgmpy)
temporal     taxas de falha exponenciais, R(t), MTTF, B10 (modelo independente)
importancia  inferência diagnóstica e medidas de importância
dematel      recálculo do DEMATEL e arcos causais acíclicos
dependente   modelo dependente (Noisy-OR calibrado) e R(t)/MTTF exatos
mitigacao    cenários de mitigação
graficos     desenho da rede
saida        salvar figuras, tabelas (CSV/Excel) e logs
"""
