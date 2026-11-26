"""Etapa 0 — Dados de entrada (Tabela 4 de Zhang et al., 2026)."""
import pandas as pd

# evento, descrição, CFP, FP (Tabela 4)
DADOS = [
    ("X1",  "Inclusion enrichment",                          0.773, 0.204),
    ("X2",  "Excessive H2 concentration in vessel",          0.842, 0.148),
    ("X3",  "Temperature-induced phase transformation",      0.440, 0.036),
    ("X4",  "Incoherent NbC precipitation",                  0.854, 0.136),
    ("X5",  "Excessive H2 charging/discharging pressure",    0.586, 0.065),
    ("X6",  "Al-Mg oxide defects in liner",                  0.512, 0.047),
    ("X7",  "Al-Mg-Ca oxide defects in liner",               0.497, 0.043),
    ("X8",  "Abnormal hydrogen purity",                      0.632, 0.095),
    ("X9",  "H2S contamination",                             0.821, 0.161),
    ("X10", "Residual moisture",                             0.418, 0.034),
    ("X11", "Service temperature above design limit",        0.535, 0.051),
    ("X12", "Internal pH imbalance",                         0.429, 0.035),
    ("X13", "Sulfur segregation",                            0.732, 0.225),
    ("X14", "Excess phosphorus content",                     0.718, 0.238),
    ("X15", "Inhomogeneous manganese distribution",          0.425, 0.034),
    ("X16", "Silicon anomaly",                               0.406, 0.032),
    ("X17", "Aluminum alloy anomaly",                        0.449, 0.037),
    ("X18", "Al2O3 inclusions",                              0.663, 0.107),
    ("X19", "MgO inclusions",                                0.648, 0.100),
    ("X20", "CaO inclusions",                                0.634, 0.093),
    ("X21", "SiO2 inclusions",                               0.619, 0.086),
    ("X22", "MnS inclusions",                                0.605, 0.080),
    ("X23", "CaS inclusions",                                0.590, 0.074),
    ("X24", "Ferrite-pearlite phase imbalance",              0.463, 0.039),
    ("X25", "Liner coating failure",                         0.694, 0.261),
    ("X26", "Surface dents or scratches",                    0.444, 0.036),
    ("X27", "Weld crack propagation",                        0.534, 0.050),
    ("X28", "Stress concentration from corrosion defects",   0.854, 0.136),
    ("X29", "Manufacturing defects (weld porosity)",         0.802, 0.176),
    ("X30", "Pre-strain accumulation",                       0.483, 0.041),
    ("X31", "Excessive welding residual stress",             0.861, 0.128),
    ("X32", "Axial tensile stress overload",                 0.657, 0.111),
    ("X33", "Fatigue from high-frequency H2 cycling",        0.681, 0.275),
    ("X34", "Microcracks from thermal stress",               0.503, 0.045),
    ("X35", "Pressure fluctuations (H2 permeation)",         0.836, 0.143),
]

EVENTOS = [d[0] for d in DADOS]

# Grupos (Fig. 4): nó intermediário imediatamente acima de cada evento básico
GRUPO = {}
for x in ["X1", "X2", "X3", "X4", "X5", "X6", "X7"]: GRUPO[x] = "E1"
for x in ["X8", "X9", "X10", "X11", "X12"]: GRUPO[x] = "E5"
for x in [f"X{i}" for i in range(13, 24)]: GRUPO[x] = "E10"
for x in ["X24", "X25"]: GRUPO[x] = "E11"
for x in ["X26", "X27", "X28", "X29", "X30"]: GRUPO[x] = "E7"
for x in ["X31", "X32"]: GRUPO[x] = "E8"
for x in ["X33", "X34", "X35"]: GRUPO[x] = "E9"

# 7 core factors do DEMATEL (Tabela 9)
CORE = ["X2", "X4", "X9", "X28", "X29", "X31", "X35"]


def onisawa(cfp, eta=1.0):
    """Eq. 2 do artigo: FP = 10^-K, K = [(1-CFP)/CFP]^(1/3) * 2.301."""
    k = ((1 - cfp) / cfp) ** (1 / 3) * 2.301 * eta
    return 10 ** (-k)


def eq10_sem_raiz(cfp):
    """Eq. 10 do artigo (sem a raiz cúbica), para comparação."""
    k = ((1 - cfp) / cfp) * 2.301
    return 10 ** (-k)


def carregar_eventos():
    """DataFrame com CFP, FP publicados (A), FP recalculados (B) e grupo de cada evento."""
    df = pd.DataFrame(DADOS, columns=["Evento", "Descricao", "CFP", "FP_A"]).set_index("Evento")
    df["Grupo"] = df.index.map(GRUPO)
    df["FP_B"] = onisawa(df["CFP"])
    df["FP_eq10"] = eq10_sem_raiz(df["CFP"])
    return df


def cenarios(df=None):
    """Dicionário {"A": {Xi: FP}, "B": {Xi: FP}}."""
    df = carregar_eventos() if df is None else df
    return {"A": df["FP_A"].to_dict(), "B": df["FP_B"].to_dict()}
