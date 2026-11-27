# Time-Dependent Reliability Assessment of Hydrogen Embrittlement Failure in High-Pressure Storage Tanks Using Bayesian Networks

Análise de confiabilidade dependente do tempo, por **Rede Bayesiana (BN)**, da falha por fragilização por hidrogênio (HE) em tanques de armazenamento de H₂. A rede foi construída a partir da árvore de falhas fuzzy e do DEMATEL de:

> Zhang, J. et al. (2026). *Risk analysis of hydrogen embrittlement failure in hydrogen storage tanks based on fuzzy fault tree–DEMATEL*. Journal of Energy Storage, 144, 119742. https://doi.org/10.1016/j.est.2025.119742

**Leia a discussão dos resultados em [`docs/discussao.md`](docs/discussao.md).**

## Decisões de modelagem

- BN **estática** com eventos básicos **independentes**, nós binários {ok, falha} e portas OR.
- Tempo de missão **T = 40 anos**; falhas dos eventos básicos com distribuição **exponencial**.
- Cenário principal **B**: FP recalculados pela função de Onisawa, porque a Tabela 4 do artigo não é reproduzível. O cenário A (FP publicados) entra na robustez.
- O DEMATEL **não entra nas probabilidades**. Ele caracteriza a estrutura causal (DAG dos core factors), que serve de base para trabalho futuro.

## Etapas

![Fluxograma](resultados/figuras/00_fluxograma_metodologia.png)

| Etapa | Script | Conteúdo |
|---|---|---|
| 1 | `etapa1_dados.py` | Input data: 35 eventos, reavaliação dos FP, cenários A e B |
| 2 | `etapa2_rede.py` | Fault tree → BN e verificação |
| 3 | `etapa3_tempo.py` | Mission time: λᵢ, R(t), MTTF, B10 |
| 4 | `etapa4_inferencia.py` | 4.1 Qualitativa (cortes mínimos, estrutura) · 4.2 Quantitativa (predição, diagnóstico, importância) |
| 5 | `etapa5_dematel.py` | Causal dependency structure: recálculo do DEMATEL e DAG dos core factors |
| 6 | `etapa6_mitigacao.py` | Mitigation: individual, por cadeia e abrangente |
| 7 | `etapa7_robustez.py` | Robustness: cenário A × B, tempo de missão, porta FAULT, Monte Carlo nos fatores de mitigação |

## Estrutura do repositório

```
├── README.md
├── requirements.txt
├── src/hebn/                  # código reutilizável (pacote Python)
│   ├── config.py              #   título, T, cenário, parâmetros de robustez, caminhos
│   ├── dados.py               #   Tabela 4, função de Onisawa, cenários A/B
│   ├── rede.py                #   estrutura da árvore e construção da BN (pgmpy)
│   ├── temporal.py            #   λ, R(t), MTTF, B10
│   ├── qualitativa.py         #   cortes e caminhos mínimos (MOCUS)
│   ├── importancia.py         #   diagnóstico e medidas de importância
│   ├── dematel.py             #   DEMATEL recalculado e DAG
│   ├── mitigacao.py           #   fatores e cenários de mitigação
│   ├── graficos.py            #   rede, fluxograma, diagrama causal, DAG
│   ├── saida.py               #   figuras, tabelas, Excel e logs
│   └── dependente.py          #   (exploratório) Noisy-OR calibrado
├── etapas/                    # um script por etapa + executar_tudo.py
│   └── exploratorio/          # modelo dependente (trabalho futuro), fora do pipeline
├── notebooks/
│   ├── RedesBayesianas_Colab.ipynb                       # roda o projeto no Colab
│   └── original/RedesBayesianas_FH_T40_original.ipynb    # notebook original
├── resultados/
│   ├── figuras/               # PNG 300 dpi, prefixo = etapa (textos em inglês)
│   ├── tabelas/               # CSV de cada tabela
│   ├── logs/                  # saída de texto de cada etapa + síntese
│   ├── resultados.xlsx        # todas as tabelas, uma aba por tabela
│   ├── indicadores.json       # números-chave da síntese
│   └── exploratorio/          # saídas do modelo dependente
├── docs/
│   ├── discussao.md                    # discussão dos resultados, etapa por etapa
│   └── trabalho_futuro_noisy_or.md     # Noisy-OR e calibração (trabalho futuro)
└── referencias/README.md
```

## Como rodar

### No computador

```bash
pip install -r requirements.txt
python etapas/executar_tudo.py                              # as 7 etapas
python etapas/etapa4_inferencia.py                          # ou só uma etapa
python etapas/exploratorio/modelo_dependente_noisyor.py     # análise exploratória (opcional)
```

### No Google Colab

Abra [`notebooks/RedesBayesianas_Colab.ipynb`](notebooks/RedesBayesianas_Colab.ipynb) no Colab (*Arquivo → Abrir notebook → GitHub*) e execute *Ambiente de execução → Executar tudo*.

## Como alterar parâmetros

Em [`src/hebn/config.py`](src/hebn/config.py):

| Parâmetro | Padrão | Significado |
|---|---|---|
| `T_MISSAO` | 40.0 | tempo de missão (anos) |
| `CENARIO_PRINCIPAL` | `"B"` | `"A"` = FP publicados, `"B"` = FP recalculados |
| `T_SENSIBILIDADE` | 20–60 | tempos de missão testados na robustez |
| `Q_FAULT` | 1,0–0,6 | valores de q da porta FAULT (Noisy-OR) na robustez |
| `N_MONTE_CARLO` | 5000 | amostras na incerteza dos fatores de mitigação |

Os fatores de mitigação ficam em [`src/hebn/mitigacao.py`](src/hebn/mitigacao.py). Depois de alterar algum parâmetro, rode `executar_tudo.py` de novo.
