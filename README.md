# Redes Bayesianas — fragilização por hidrogênio em tanques de H₂

Análise de confiabilidade por **Rede Bayesiana (BN)** da falha por fragilização por hidrogênio (HE) em tanques de armazenamento de H₂. A rede foi construída a partir da árvore de falhas fuzzy e do DEMATEL de:

> Zhang, J. et al. (2026). *Risk analysis of hydrogen embrittlement failure in hydrogen storage tanks based on fuzzy fault tree–DEMATEL*. Journal of Energy Storage, 144, 119742. https://doi.org/10.1016/j.est.2025.119742

**Leia a discussão dos resultados em [`docs/discussao.md`](docs/discussao.md).**

## Decisões de modelagem

- BN **estática**, com eventos binários {ok, falha} e portas OR.
- Tempo de missão **T = 40 anos**; falhas dos eventos básicos com distribuição **exponencial**.
- Cenário principal **B**: FP recalculados pela função de Onisawa (Eq. 2), porque a Tabela 4 do artigo não é reproduzível.
- Modelo dependente: arcos causais do DEMATEL recalculado (acíclicos), com CPTs Noisy-OR calibradas para preservar as marginais.

## Estrutura do repositório

```
├── README.md
├── requirements.txt
├── src/hebn/                  # código reutilizável (pacote Python)
│   ├── config.py              #   constantes (T = 40 anos, cenário, κ) e caminhos
│   ├── dados.py               #   Tabela 4, função de Onisawa, cenários A/B
│   ├── rede.py                #   estrutura da árvore e construção da BN (pgmpy)
│   ├── temporal.py            #   λ, R(t), MTTF, B10
│   ├── importancia.py         #   inferência diagnóstica e medidas de importância
│   ├── dematel.py             #   DEMATEL recalculado e arcos acíclicos
│   ├── dependente.py          #   modelo dependente (Noisy-OR calibrado)
│   ├── mitigacao.py           #   cenários de mitigação
│   ├── graficos.py            #   desenho da rede
│   └── saida.py               #   salvar figuras, tabelas, Excel e logs
├── etapas/                    # um script por etapa da metodologia
│   ├── etapa0_dados.py
│   ├── etapa1_rede.py
│   ├── etapa2_temporal.py
│   ├── etapa3_inferencia.py
│   ├── etapa4_dependente.py
│   ├── etapa5_mitigacao.py
│   ├── etapa6_robustez.py
│   └── executar_tudo.py       #   roda tudo, gera a síntese e a planilha consolidada
├── notebooks/
│   ├── RedesBayesianas_Colab.ipynb          # roda o projeto no Google Colab
│   └── original/RedesBayesianas_FH_T40_original.ipynb   # notebook original (preservado)
├── resultados/
│   ├── figuras/               # PNG (300 dpi), prefixo = número da etapa
│   ├── tabelas/               # CSV de cada tabela
│   ├── logs/                  # saída de texto de cada etapa
│   ├── resultados.xlsx        # todas as tabelas, uma aba por tabela
│   └── indicadores.json       # números-chave usados na síntese
├── docs/discussao.md          # discussão dos resultados, etapa por etapa
└── referencias/README.md      # referência do artigo base
```

## Etapas

| Etapa | Script | Conteúdo |
|---|---|---|
| 0 | `etapa0_dados.py` | Tabela 4, recálculo dos FP por Onisawa, cenários A e B |
| 1 | `etapa1_rede.py` | Árvore de falhas → BN (portas OR) e validação |
| 2 | `etapa2_temporal.py` | λᵢ, R(t), MTTF, vida B10, contribuição dos ramos |
| 3 | `etapa3_inferencia.py` | Inferência diagnóstica e medidas de importância |
| 4 | `etapa4_dependente.py` | DEMATEL recalculado, arcos causais, Noisy-OR calibrado |
| 5 | `etapa5_mitigacao.py` | Mitigação individual, por cadeia e abrangente |
| 6 | `etapa6_robustez.py` | Cenário A × B, sensibilidade a κ, Noisy-OR em FAULT |

## Como rodar

### No computador

```bash
pip install -r requirements.txt
python etapas/executar_tudo.py          # todas as etapas
python etapas/etapa4_dependente.py      # ou só uma etapa
```

### No Google Colab

Abra [`notebooks/RedesBayesianas_Colab.ipynb`](notebooks/RedesBayesianas_Colab.ipynb) no Colab (*Arquivo → Abrir notebook → GitHub*) e execute *Ambiente de execução → Executar tudo*. O notebook clona este repositório, instala as dependências e roda cada etapa, mostrando as figuras.

## Como alterar parâmetros

Os parâmetros principais estão em [`src/hebn/config.py`](src/hebn/config.py):

| Parâmetro | Padrão | Significado |
|---|---|---|
| `T_MISSAO` | 40.0 | tempo de missão (anos) |
| `CENARIO_PRINCIPAL` | `"B"` | `"A"` = FP publicados, `"B"` = FP recalculados |
| `FRACAO_KAPPA` | 0.5 | força das dependências como fração de κ_max |

Os fatores de mitigação ficam em [`src/hebn/mitigacao.py`](src/hebn/mitigacao.py). Depois de alterar algum parâmetro, rode `executar_tudo.py` de novo para regenerar figuras, tabelas e planilha.
