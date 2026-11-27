"""Constantes globais e caminhos do projeto."""
from pathlib import Path

TITULO = ("Time-Dependent Reliability Assessment of Hydrogen Embrittlement Failure "
          "in High-Pressure Storage Tanks Using Bayesian Networks")

ESTADOS = ["ok", "falha"]   # índice 0 = ok, índice 1 = falha
T_MISSAO = 40.0             # anos (Yan et al., 2014 — ref. [22] do artigo base)
CENARIO_PRINCIPAL = "B"     # A = FP publicados; B = FP recalculados (Onisawa)

# Robustez (Etapa 7)
T_SENSIBILIDADE = [20.0, 30.0, 40.0, 50.0, 60.0]   # tempos de missão alternativos (anos)
Q_FAULT = [1.0, 0.9, 0.8, 0.6]                      # Noisy-OR na porta FAULT
N_MONTE_CARLO = 5000                                 # incerteza nos fatores de mitigação
SEMENTE = 2026

# Apenas para a análise exploratória do modelo dependente (trabalho futuro)
FRACAO_KAPPA = 0.5

RAIZ = Path(__file__).resolve().parents[2]
RESULTADOS = RAIZ / "resultados"
FIGURAS = RESULTADOS / "figuras"
TABELAS = RESULTADOS / "tabelas"
LOGS = RESULTADOS / "logs"
