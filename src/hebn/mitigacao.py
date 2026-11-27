"""Etapa 6 — Cenários de mitigação (redução da taxa de falha do evento mitigado)."""
from .dados import CORE
from .dematel import CAMINHOS

FATOR_MIT = {   # multiplicador da taxa (hipótese de modelagem; base: Tabela 11 do artigo)
    "X2": 0.40,   # monitoramento de H2 + armadilhas de hidrogênio
    "X9": 0.30,   # filtração multiestágio de H2S
    "X4": 0.50,   # envelhecimento em duas etapas / microligas
    "X28": 0.50,  # revestimento Al-Si-Cr + laser shock peening
    "X29": 0.40,  # soldagem por feixe de elétrons + inspeção PAUT
    "X31": 0.15,  # tratamento térmico pós-solda + shot peening
    "X35": 0.35,  # acumulador hidráulico + controle PID fuzzy
}
NOMES_MIT = {"X2": "Monitoramento H2", "X9": "Controle H2S", "X4": "Tratamento térmico NbC",
             "X28": "Revestimento anticorrosão", "X29": "Soldagem de precisão",
             "X31": "Alívio de tensões pós-solda", "X35": "Amortecimento de pressão"}
NOMES_MIT_EN = {"X2": "H2 monitoring", "X9": "H2S control", "X4": "NbC heat treatment",
                "X28": "Anti-corrosion coating", "X29": "Precision welding",
                "X31": "Post-weld stress relief", "X35": "Pressure damping"}
NOMES_CADEIA_EN = {"C1 corrosão–permeação": "C1 Corrosion–permeation",
                   "C2 defeitos de fabricação": "C2 Manufacturing defects",
                   "C3 ambiente–material": "C3 Environment–material",
                   "C4 fadiga dinâmica": "C4 Dynamic loading–fatigue"}

# nome -> (lista de eventos mitigados, rótulo em inglês para figuras)
CENARIOS_MIT = {f"M — {NOMES_MIT[x]} ({x})": ([x], f"{NOMES_MIT_EN[x]} ({x})") for x in CORE}
CENARIOS_MIT.update({f"Cadeia {k}": (v, f"Chain {NOMES_CADEIA_EN[k]}") for k, v in CAMINHOS.items()})
CENARIOS_MIT["Abrangente (7 core)"] = (CORE, "Comprehensive (7 core factors)")


def aplicar_ind(lam, mitigados, fatores=FATOR_MIT):
    """Taxas λ com as reduções aplicadas aos eventos mitigados (modelo independente)."""
    return {x: l * (fatores[x] if x in mitigados else 1.0) for x, l in lam.items()}


def aplicar(modelo, mitigados, fatores=FATOR_MIT):
    """Versão para o modelo dependente (exploratório): (λ eventos, λ° intrínsecas)."""
    lam_i = aplicar_ind(modelo.lam, mitigados, fatores)
    lam_o = {f: l * (fatores[f] if f in mitigados else 1.0) for f, l in modelo.lam_intr.items()}
    return lam_i, lam_o
