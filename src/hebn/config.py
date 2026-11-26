"""Constantes globais e caminhos do projeto."""
from pathlib import Path

ESTADOS = ["ok", "falha"]   # índice 0 = ok, índice 1 = falha
T_MISSAO = 40.0             # anos (Yan et al., 2014 — ref. [22] do artigo)
CENARIO_PRINCIPAL = "B"     # A = FP publicados; B = FP recalculados (Onisawa)
FRACAO_KAPPA = 0.5          # κ = 50% do máximo viável (sensibilidade na Etapa 6)

RAIZ = Path(__file__).resolve().parents[2]
RESULTADOS = RAIZ / "resultados"
FIGURAS = RESULTADOS / "figuras"
TABELAS = RESULTADOS / "tabelas"
LOGS = RESULTADOS / "logs"
