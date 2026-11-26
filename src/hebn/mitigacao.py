"""Etapa 5 — Cenários de mitigação (redução da taxa de falha do evento mitigado)."""
from .dados import CORE
from .dematel import CAMINHOS

FATOR_MIT = {   # multiplicador da taxa (hipótese de modelagem)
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

CENARIOS_MIT = {f"M — {NOMES_MIT[x]} ({x})": [x] for x in CORE}
CENARIOS_MIT.update({f"Cadeia {k}": v for k, v in CAMINHOS.items()})
CENARIOS_MIT["Abrangente (7 core)"] = CORE


def aplicar(modelo, mitigados, fatores=FATOR_MIT):
    """Retorna (λ dos eventos, λ° intrínsecas) com as reduções aplicadas."""
    lam_i = {x: l * (fatores[x] if x in mitigados else 1.0) for x, l in modelo.lam.items()}
    lam_o = {f: l * (fatores[f] if f in mitigados else 1.0) for f, l in modelo.lam_intr.items()}
    return lam_i, lam_o
