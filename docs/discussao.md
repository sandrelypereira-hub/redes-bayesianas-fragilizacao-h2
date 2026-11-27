# Time-Dependent Reliability Assessment of Hydrogen Embrittlement Failure in High-Pressure Storage Tanks Using Bayesian Networks

**Discussão dos resultados**
Base: Zhang et al. (2026), *Journal of Energy Storage* 144, 119742 (FFTA–DEMATEL).
Configuração: cenário B (FP recalculados), tempo de missão T = 40 anos, lei exponencial, Rede Bayesiana (BN) com eventos básicos independentes.

> Todos os números abaixo vêm de `python etapas/executar_tudo.py`. As tabelas completas estão em
> [`resultados/tabelas/`](../resultados/tabelas) e na planilha [`resultados/resultados.xlsx`](../resultados/resultados.xlsx);
> as saídas de texto de cada etapa, em [`resultados/logs/`](../resultados/logs). Os textos das figuras estão em inglês para uso direto no artigo.
>
> Quando o texto diz **"Tabela N do artigo"**, trata-se da tabela de Zhang et al. (2026). Os dados numéricos dessas tabelas estão reproduzidos e os textos, resumidos, sempre com a fonte indicada.

**Sumário:** [1 Input data](#1-input-data) · [2 Fault tree → BN](#2-fault-tree--bn) · [3 Mission time](#3-mission-time) · [4 Inference](#4-inference) · [5 Causal dependency structure](#5-causal-dependency-structure) · [6 Mitigation](#6-mitigation) · [7 Robustness](#7-robustness) · [Síntese](#síntese)

![Methodology flowchart](../resultados/figuras/00_fluxograma_metodologia.png)

**Escopo.** Toda a análise probabilística (Etapas 2, 3, 4, 6 e 7) é feita na BN com eventos básicos **independentes**, equivalente à árvore de falhas do artigo base, acrescida de uma dimensão temporal. O DEMATEL (Etapa 5) **não altera as probabilidades da rede**. Ele é usado para caracterizar a estrutura causal entre os fatores principais e para construir um grafo acíclico (DAG) que serve de base para trabalho futuro. A quantificação dessas dependências (Noisy-OR) está documentada à parte, em [trabalho_futuro_noisy_or.md](trabalho_futuro_noisy_or.md).

---

## 1 Input data

Os dados de entrada são os 35 eventos básicos da **Tabela 4 do artigo**. Cada evento tem um escore de possibilidade (CFP), obtido das notas de especialistas, e uma probabilidade de falha (FP).

**Preparação dos dados.** Os FP publicados não são reproduzidos pela função de Onisawa (Eq. 2 do artigo), FP = 10^−K com K = [(1 − CFP)/CFP]^(1/3) × 2,301, aplicada aos próprios CFP. Para X1 (CFP = 0,773), o artigo traz FP = 0,204, mas a equação dá 0,0296. Além disso, a ordem dos FP publicados não acompanha a dos CFP (Spearman = 0,920, com 66 pares invertidos), embora a função seja crescente. Por isso foram definidos dois cenários: **A**, com os FP publicados, e **B**, com os FP recalculados pela Eq. 2. O cenário B é o principal. Ele é também o único em que os sete eventos mais prováveis coincidem com os sete *core factors* escolhidos pelo artigo para o DEMATEL (7/7, contra 2/7 no cenário A). O cenário A é mantido na análise de robustez (Etapa 7).

| Evento | Descrição | Grupo | CFP | FP cenário A (publicado) | FP cenário B (Onisawa) |
|---|---|---|---|---|---|
| X1 | Inclusion enrichment | E1 | 0,773 | 0,204 | 0,0296 |
| X2 | Excessive H2 concentration in vessel | E1 | 0,842 | 0,148 | 0,0482 |
| X3 | Temperature-induced phase transformation | E1 | 0,440 | 0,036 | 0,0032 |
| X4 | Incoherent NbC precipitation | E1 | 0,854 | 0,136 | 0,0528 |
| X5 | Excessive H2 charging/discharging pressure | E1 | 0,586 | 0,065 | 0,0089 |
| X6 | Al-Mg oxide defects in liner | E1 | 0,512 | 0,047 | 0,0054 |
| X7 | Al-Mg-Ca oxide defects in liner | E1 | 0,497 | 0,043 | 0,0049 |
| X8 | Abnormal hydrogen purity | E5 | 0,632 | 0,095 | 0,0120 |
| X9 | H2S contamination | E5 | 0,821 | 0,161 | 0,0412 |
| X10 | Residual moisture | E5 | 0,418 | 0,034 | 0,0027 |
| X11 | Service temperature above design limit | E5 | 0,535 | 0,051 | 0,0064 |
| X12 | Internal pH imbalance | E5 | 0,429 | 0,035 | 0,0029 |
| X13 | Sulfur segregation | E10 | 0,732 | 0,225 | 0,0226 |
| X14 | Excess phosphorus content | E10 | 0,718 | 0,238 | 0,0206 |
| X15 | Inhomogeneous manganese distribution | E10 | 0,425 | 0,034 | 0,0029 |
| X16 | Silicon anomaly | E10 | 0,406 | 0,032 | 0,0024 |
| X17 | Aluminum alloy anomaly | E10 | 0,449 | 0,037 | 0,0034 |
| X18 | Al2O3 inclusions | E10 | 0,663 | 0,107 | 0,0146 |
| X19 | MgO inclusions | E10 | 0,648 | 0,100 | 0,0133 |
| X20 | CaO inclusions | E10 | 0,634 | 0,093 | 0,0121 |
| X21 | SiO2 inclusions | E10 | 0,619 | 0,086 | 0,0110 |
| X22 | MnS inclusions | E10 | 0,605 | 0,080 | 0,0101 |
| X23 | CaS inclusions | E10 | 0,590 | 0,074 | 0,0092 |
| X24 | Ferrite-pearlite phase imbalance | E11 | 0,463 | 0,039 | 0,0038 |
| X25 | Liner coating failure | E11 | 0,694 | 0,261 | 0,0177 |
| X26 | Surface dents or scratches | E7 | 0,444 | 0,036 | 0,0033 |
| X27 | Weld crack propagation | E7 | 0,534 | 0,050 | 0,0063 |
| X28 | Stress concentration from corrosion defects | E7 | 0,854 | 0,136 | 0,0528 |
| X29 | Manufacturing defects (weld porosity) | E7 | 0,802 | 0,176 | 0,0360 |
| X30 | Pre-strain accumulation | E7 | 0,483 | 0,041 | 0,0044 |
| X31 | Excessive welding residual stress | E8 | 0,861 | 0,128 | 0,0559 |
| X32 | Axial tensile stress overload | E8 | 0,657 | 0,111 | 0,0140 |
| X33 | Fatigue from high-frequency H2 cycling | E9 | 0,681 | 0,275 | 0,0163 |
| X34 | Microcracks from thermal stress | E9 | 0,503 | 0,045 | 0,0051 |
| X35 | Pressure fluctuations (H2 permeation) | E9 | 0,836 | 0,143 | 0,0460 |

*Fonte: CFP e FP do cenário A — Zhang et al. (2026), Tabela 4. FP do cenário B — cálculo deste trabalho. Grupo = porta imediata na Fig. 4 do artigo.*

![FP nos cenários A e B](../resultados/figuras/01_FP_cenarios_A_B.png)

---

## 2 Fault tree → BN

A árvore de falhas da **Fig. 4 do artigo** foi convertida nó a nó. Cada evento virou uma variável binária {ok, falha}. Os 35 eventos básicos são nós raiz com P(falha) = FPᵢ, e cada porta OR virou uma tabela de probabilidade condicional determinística: o nó falha se pelo menos um dos filhos falhar.

| Nó | Descrição (Fig. 4 do artigo) | Entradas da porta OR |
|---|---|---|
| FAULT | HE failure of the tank | E1, E2, E3, E4 |
| E1 | Hydrogen bubble formation | X1–X7 |
| E2 | Hydrogen-induced cracking | E5, E6 |
| E3 | Stress-dominated failure | E7, E8 |
| E4 | Cyclic loading / thermal stress | E9 |
| E5 | Environmental factors | X8–X12 |
| E6 | Material factors | E10, E11 |
| E7 | External stress | X26–X30 |
| E8 | Residual stress | X31, X32 |
| E9 | H2 charging/discharging cycles | X33–X35 |
| E10 | Defects in material composition | X13–X23 |
| E11 | Harsh service environment | X24, X25 |

*Fonte: estrutura — Zhang et al. (2026), Fig. 4 e Tabela 1.*

![Estrutura da BN](../resultados/figuras/02_estrutura_BN.png)

**Verificação.** A rede tem 47 nós e 46 arcos. Com eventos independentes e só portas OR, P(FAULT) = 1 − Π(1 − FPᵢ). A probabilidade calculada pela BN (eliminação de variáveis) coincide com essa expressão nos dois cenários: 0,458058 (B) e 0,980052 (A), com diferença zero na precisão numérica. A conversão preserva, portanto, a lógica e as probabilidades da árvore original.

---

## 3 Mission time

O artigo base não tem dimensão temporal: os FP vêm de avaliações linguísticas sem período de exposição. Neste trabalho, adota-se **T = 40 anos** (Yan et al., 2014, citado pelo artigo) e assume-se que FPᵢ é a probabilidade de o evento ocorrer até T, com taxa de falha constante:

λᵢ = −ln(1 − FPᵢ)/T  ·  pᵢ(t) = 1 − e^(−λᵢt)  ·  R(t) = e^(−Λt), Λ = Σλᵢ  ·  MTTF = 1/Λ  ·  B10 = −ln(0,9)/Λ

| Métrica | Cenário A | Cenário B |
|---|---|---|
| Λ (falhas/ano) | 0,0979 | **0,0153** |
| R(40) | 0,020 | **0,542** |
| MTTF (anos) | 10,2 | **65,3** |
| B10 (anos) | 1,1 | **6,9** |

![R(t) e contribuição dos ramos](../resultados/figuras/03_R_t_e_ramos.png)

**Verificação.** O R(t) analítico coincide com o calculado pela BN em t = 5, 10, 20, 30 e 40 anos (diferença máxima ≈ 10⁻¹⁶).

**Discussão.** No cenário B, o MTTF (65 anos) supera o tempo de missão, mas a vida B10 é de apenas 6,9 anos. Como a distribuição é exponencial, cerca de 63% das unidades falhariam antes do MTTF, e 10% antes de 7 anos. A taxa constante distribui as falhas desde o início da operação, enquanto a fragilização por hidrogênio é um processo de degradação acumulativa. Por isso, os valores absolutos devem ser lidos de forma **comparativa** (entre cenários, mitigações e hipóteses), e não como previsão de vida. O cenário A leva a um MTTF de 10 anos e a R(40) = 2%, incompatíveis com um vaso de pressão certificado, o que reforça a escolha do cenário B.

Na decomposição da taxa do sistema (cenário B), o trincamento induzido por hidrogênio (E2) responde por 34,4% de Λ, a falha dominada por tensões (E3) por 28,8%, a formação de bolhas (E1) por 25,5% e o carregamento cíclico (E4) por 11,2%. No cenário A, E2 concentra 49,5%, porque os FP publicados inflam justamente os eventos de composição do material (X13, X14, X25).

---

## 4 Inference

### 4.1 Análise qualitativa: cortes mínimos e estrutura

Os cortes mínimos (*minimal cut sets*, MCS) foram obtidos pelo algoritmo MOCUS, implementado de forma genérica para portas OR e AND ([`src/hebn/qualitativa.py`](../src/hebn/qualitativa.py)).

| Resultado | Valor |
|---|---|
| Nº de cortes mínimos | **35, todos de ordem 1** (cada evento básico sozinho) |
| Nº de caminhos mínimos (*path sets*) | **1**, com os 35 eventos |
| Importância estrutural | igual para os 35 eventos (5,8 × 10⁻¹¹ = 0,5³⁴) |
| Profundidade até o topo | 7 eventos a 2 níveis (E1), 15 a 3 níveis, 13 a 4 níveis |

| Ramo | Nº de cortes | Participação em Λ (%) |
|---|---|---|
| E1 Hydrogen bubble formation | 7 | 25,5 |
| E2 Hydrogen-induced cracking | 18 | 34,4 |
| E3 Stress-dominated failure | 7 | 28,8 |
| E4 Cyclic loading / thermal stress | 3 | 11,2 |

![Cortes mínimos](../resultados/figuras/04a_cortes_minimos.png)

**Discussão.** Do ponto de vista estrutural, o tanque é um **sistema em série**. Qualquer um dos 35 eventos básicos, sozinho, leva à falha (35 cortes de ordem 1), e o sistema só funciona se todos os 35 estiverem "ok" (um único caminho mínimo). Três consequências diretas:
- **Não há redundância nem defesa em profundidade** na árvore: cada evento é um ponto único de falha. A importância estrutural é a mesma para todos, e a priorização depende **apenas das probabilidades**.
- **O número de eventos não determina o risco.** E2 tem 18 cortes (51% dos eventos), mas responde por 34% da taxa do sistema. E8 tem 2 cortes (X31, X32) e responde por 11,7%, quase o mesmo que os 5 de E5 (10,8%). A porta E10, com 11 tipos de inclusão e segregação, soma 20,1%.
- **O risco está concentrado.** No diagrama de Pareto, os **7 cortes mais prováveis são exatamente os 7 core factors** do DEMATEL e respondem por **55,7%** de Λ; 15 cortes cobrem 80%. Os outros 28 eventos somam 44%, uma "cauda longa" que nenhuma mitigação focada em poucos fatores alcança.

### 4.2 Análise quantitativa: predição, R(t), diagnóstico e importância

**Inferência preditiva.**

| t (anos) | P(FAULT) | R(t) | P(E1) | P(E2) | P(E3) | P(E4) |
|---|---|---|---|---|---|---|
| 5 | 0,074 | 0,926 | 0,019 | 0,026 | 0,022 | 0,009 |
| 10 | 0,142 | 0,858 | 0,038 | 0,051 | 0,043 | 0,017 |
| 20 | 0,264 | 0,736 | 0,075 | 0,100 | 0,085 | 0,034 |
| 30 | 0,368 | 0,632 | 0,111 | 0,146 | 0,124 | 0,050 |
| 40 | 0,458 | 0,542 | 0,145 | 0,190 | 0,162 | 0,066 |

![Predição e diagnóstico](../resultados/figuras/04b_predicao_diagnostico.png)

**Inferência diagnóstica.** Dado que o tanque falhou (t = 40), as causas mais prováveis são X31 (tensão residual de soldagem, 12,2%), X4 e X28 (11,5% cada), X2 (10,5%) e X35 (10,1%). Entre os ramos, o trincamento induzido (E2) é o mais provável (41,5%), seguido de E3 (35,4%), E1 (31,6%) e E4 (14,5%). Essas probabilidades somam mais que 100% porque mais de um modo pode estar ativo ao mesmo tempo.

Nessa configuração, porém, o diagnóstico tem uma limitação: como cada evento sozinho causa a falha, P(Xᵢ | FAULT) = pᵢ / P(FAULT). Todas as probabilidades a priori são apenas multiplicadas pela mesma constante (1/0,458 = 2,18), e **a ordem não muda**. A inferência diagnóstica fica mais informativa quando há **evidência sobre o modo de falha**, como numa análise pós-falha que identifica o mecanismo. Os três eventos mais prováveis dado cada modo observado são:

| Modo observado | 1º | 2º | 3º |
|---|---|---|---|
| E1 Bubble formation | X4 (0,365) | X2 (0,333) | X1 (0,204) |
| E2 H-induced cracking | X9 (0,217) | X13 (0,119) | X14 (0,109) |
| E3 Stress-dominated | X31 (0,345) | X28 (0,326) | X29 (0,222) |
| E4 Cyclic / thermal | **X35 (0,693)** | X33 (0,246) | X34 (0,077) |

*Tabela completa: [`04b_diagnostico_por_modo.csv`](../resultados/tabelas/04b_diagnostico_por_modo.csv).*

Com a evidência do modo, a probabilidade da causa mais provável sobe 2,4 a 6,9 vezes em relação ao diagnóstico só com FAULT. Num ramo com poucos eventos, o diagnóstico fica quase conclusivo: se o mecanismo for fadiga/carregamento cíclico (E4), X35 (flutuação de pressão) responde por 69% da probabilidade. Esse tipo de inferência, de **raciocinar a partir da evidência observada**, é a principal vantagem prática da BN sobre o cálculo da árvore de falhas.

**Medidas de importância.**

![Importâncias](../resultados/figuras/04b_importancias.png)

| Medida | Resultado (t = 40, cenário B) |
|---|---|
| Fussell–Vesely | X31 (0,070) > X4 = X28 (0,066) > X2 (0,060) > X35 (0,057) > X9 (0,051) > X29 (0,044); mesma ordem do CFP (Spearman = 1,000) |
| Criticidade | idêntica ao FV (diferença < 10⁻¹⁵) |
| Birnbaum | 0,543 a 0,574: varia pouco e cresce com pᵢ |
| RAW | 2,18 para todos os eventos (= 1/P(FAULT)) |
| RRW | 1,002 a 1,075, também na ordem dos pᵢ |

**Discussão.** As cinco medidas levam à **mesma ordenação**, que é a ordem dos FP. Isso é uma propriedade matemática de sistemas em série com componentes independentes, e não uma limitação do cálculo: o RAW é constante porque a falha de qualquer evento leva P(FAULT) a 1, e a criticidade coincide com o FV porque cada corte tem um único evento. Esses resultados confirmam de forma independente o que a análise qualitativa mostrou: os 7 core factors são os eventos mais importantes do sistema. Também estabelecem a **linha de base** para comparações futuras. Se as dependências causais da Etapa 5 forem incorporadas, as medidas deixam de coincidir, e a diferença em relação a esta linha de base quantifica o efeito do acoplamento.

---

## 5 Causal dependency structure

O DEMATEL do artigo foi reavaliado para caracterizar as relações causais entre os 7 core factors e organizá-las num grafo acíclico. Ele **não** entra nas probabilidades da BN.

**Preparação: recálculo do DEMATEL.** A partir da matriz de influência direta (**Tabela 7 do artigo**), o artigo normaliza com s = 3,0. Somando a própria matriz, porém, a maior soma de linha e de coluna é **3,42**. Com s = 3,0, o raio espectral da matriz normalizada é 1,0048 > 1, a série X + X² + … diverge, e a matriz total T = X(I − X)⁻¹ perde o significado. Com s = 3,42, o raio é 0,8814 e a série converge. Outro sinal da inconsistência: por definição ΣR = ΣC, e no recálculo ambas valem 51,83, mas na **Tabela 9 do artigo** ΣR = 14,07 e ΣC = 12,09. A escala absoluta de R e C muda e não tem interpretação física; importam a ordem da proeminência (R + C) e o sinal da relação (R − C).

| de \ para | X2 | X4 | X9 | X28 | X29 | X31 | X35 | Soma da linha |
|---|---|---|---|---|---|---|---|---|
| **X2** | 0,00 | 0,60 | 0,84 | 0,42 | 0,20 | 0,42 | 0,90 | 3,38 |
| **X4** | 0,42 | 0,00 | 0,24 | 0,72 | 0,60 | 0,24 | 0,42 | 2,64 |
| **X9** | 0,72 | 0,24 | 0,00 | 0,60 | 0,42 | 0,60 | 0,24 | 2,82 |
| **X28** | 0,24 | 0,60 | 0,42 | 0,00 | 0,72 | 0,84 | 0,60 | **3,42** |
| **X29** | 0,42 | 0,72 | 0,24 | 0,60 | 0,00 | 0,42 | 0,24 | 2,64 |
| **X31** | 0,24 | 0,42 | 0,60 | 0,84 | 0,24 | 0,00 | 0,72 | 3,06 |
| **X35** | 0,72 | 0,24 | 0,84 | 0,24 | 0,42 | 0,60 | 0,00 | 3,06 |
| **Soma da coluna** | 2,76 | 2,82 | 3,18 | **3,42** | 2,60 | 3,12 | 3,12 | |

*Fonte: Zhang et al. (2026), Tabela 7. Somas — cálculo deste trabalho.*

| Fator | R recalc. | C recalc. | R+C recalc. | R−C recalc. | R artigo | C artigo | R+C artigo | R−C artigo |
|---|---|---|---|---|---|---|---|---|
| X28 | 8,18 | 8,26 | **16,45** | −0,08 | 3,02 | 1,30 | **4,32** | **+1,72** |
| X31 | 7,59 | 7,79 | 15,38 | −0,20 | 1,68 | 1,76 | 3,44 | −0,08 |
| X35 | 7,55 | 7,66 | 15,21 | −0,11 | 1,95 | 1,94 | 3,89 | +0,01 |
| X2 | 8,20 | 6,84 | 15,05 | **+1,36** | 2,48 | 1,55 | 4,03 | +0,93 |
| X9 | 7,12 | 7,82 | 14,94 | −0,70 | 1,82 | 2,10 | 3,92 | −0,28 |
| X4 | 6,61 | 6,90 | 13,51 | −0,28 | 1,72 | 1,86 | 3,58 | −0,14 |
| X29 | 6,57 | 6,56 | 13,13 | +0,01 | 1,40 | 1,58 | 2,98 | −0,18 |
| **Soma** | **51,83** | **51,83** | | | **14,07** | **12,09** | | |

*Fonte: colunas "artigo" — Zhang et al. (2026), Tabela 9. Colunas "recalc." — este trabalho.*

![Diagrama causal](../resultados/figuras/05_diagrama_causal.png)

O recálculo mantém **X28 como o fator mais proeminente**, o que confirma o artigo, mas muda o papel causal. **X2 (excesso de H₂) passa a ser a principal causa** (R − C = +1,36), e X28 passa a efeito, ainda que por pouco (−0,08). O artigo atribui a X28 o menor grau de influência recebida (C = 1,30), embora a coluna de X28 na Tabela 7 tenha a maior soma (3,42).

### DAG dos core factors

As quatro cadeias causais da **Tabela 10 do artigo** foram combinadas num único grafo:

| Cadeia | Sequência | Mecanismo (resumo) |
|---|---|---|
| C1 Corrosão–permeação de H₂ | X28 → X2 → X35 | Defeitos de corrosão facilitam a entrada de H₂; flutuações de pressão aceleram sua migração |
| C2 Defeitos de fabricação | X29 → X28 → X31 | Defeitos de solda iniciam corrosão; a tensão residual acelera as trincas |
| C3 Ambiente–material | X9 → X2 → X28 | O H₂S aumenta a solubilidade de H₂, que favorece a expansão de defeitos de corrosão |
| C4 Fadiga dinâmica | X35 → X31 → X28 | Flutuações de pressão e tensão residual nucleiam trincas de fadiga |

*Fonte: Zhang et al. (2026), Tabela 10 (resumo deste trabalho).*

Combinadas, as cadeias geram oito arcos e **dois ciclos** (X28 ↔ X2 e X28 ↔ X31), que uma BN não admite. Em cada par recíproco, foi mantido o arco que sai do fator de maior R − C recalculado. Assim saem X28→X2 e X31→X28. Com os valores da Tabela 9 do artigo, a regra removeria X2→X28 no lugar de X28→X2, ou seja, o recálculo inverte o sentido desse par. O resultado é um DAG com **6 arcos**:

![DAG dos core factors](../resultados/figuras/05_dag_core_factors.png)

| Nó | Pais | Filhos | Descendentes | Papel no DAG | R−C recalc. | CPT completa (2ᵏ) | Noisy-OR (k + 1) |
|---|---|---|---|---|---|---|---|
| X29 | – | X28 | X28, X31 | causa-raiz | +0,01 | 1 | 1 |
| X9 | – | X2 | X2, X28, X31, X35 | causa-raiz | −0,70 | 1 | 1 |
| X2 | X9 | X35, X28 | X28, X31, X35 | intermediário | +1,36 | 2 | 2 |
| X35 | X2 | X31 | X31 | intermediário | −0,11 | 2 | 2 |
| X28 | X29, X2 | X31 | X31 | intermediário | −0,08 | 4 | 3 |
| X31 | X28, X35 | – | – | efeito terminal | −0,20 | 4 | 3 |

*Pesos dos arcos (t̂ = influência total normalizada pelo maior elemento fora da diagonal): X9→X2 0,77 · X2→X35 0,98 · X2→X28 0,96 · X29→X28 0,83 · X28→X31 0,98 · X35→X31 0,88. X4 não aparece em nenhuma cadeia da Tabela 10 e fica fora do DAG.*

**Discussão.**
- **Duas causas-raiz e um efeito terminal.** A ordem topológica é X29, X9 → X2 → X35, X28 → X31. X9 (contaminação por H₂S) é a única fonte que alcança todos os outros quatro fatores do grafo. X31 (tensão residual de soldagem) recebe a influência de cinco ancestrais e é, portanto, o fator mais exposto a efeitos em cascata.
- **O papel no DAG não coincide com o sinal de R − C.** X9 é causa-raiz no grafo, mas efeito líquido no DEMATEL (R − C = −0,70). O DAG reflete as **cadeias diretas** descritas pelos especialistas (Tabela 10), enquanto o R − C resume influências **diretas e indiretas** entre todos os pares. As duas leituras são complementares, e a divergência indica onde a opinião especializada precisa ser revista antes de quantificar as dependências.
- **Probabilidade e causalidade medem coisas diferentes.** Entre os core factors, a correlação entre a probabilidade diagnóstica e a proeminência é moderada e não significativa (Spearman = 0,63; p = 0,13). X31 é o evento mais provável e um efeito terminal; X28 é o mais proeminente e o 2º/3º mais provável; X2 é a principal causa e o 4º mais provável. Uma priorização baseada apenas em probabilidade, como a da Etapa 4, não enxerga essa estrutura.
- **Base para trabalho futuro.** O DAG define **quais** arcos de dependência acrescentar à BN e **em que direção**. A quantificação exige uma tabela condicional para cada filho (X2, X35, X28, X31). Com a parametrização Noisy-OR, bastam k + 1 parâmetros por nó, contra 2ᵏ de uma tabela completa, e os pesos t̂ do DEMATEL fornecem a força relativa de cada arco. Essa formulação, com a calibração que preserva os FP do artigo, está desenvolvida em [trabalho_futuro_noisy_or.md](trabalho_futuro_noisy_or.md).

---

## 6 Mitigation

O artigo propõe medidas para cada core factor (**Tabela 11 do artigo**) e para bloquear cada cadeia (**Tabela 12 do artigo**), mas não quantifica seu efeito. Aqui, cada medida é representada por um **fator multiplicativo na taxa de falha** do evento. Os fatores são hipóteses de modelagem, baseadas nas reduções físicas citadas pelo artigo.

| Evento | Medida (Tabela 11 do artigo, resumo) | Redução citada no artigo | Fator na taxa (hipótese) | Redução de Λ |
|---|---|---|---|---|
| X2 | Sensores de H₂ com alívio automático + armadilhas de hidrogênio | concentração local −40 a 60% | 0,40 | 4,8% |
| X4 | Envelhecimento em duas etapas + microligas (Nb, V) | carbonetos ≤ 200 nm | 0,50 | 4,4% |
| X9 | Filtração em múltiplos estágios + vedação dupla | remoção de H₂S ≥ 99,9% | 0,30 | 4,8% |
| X28 | Revestimento Al-Si-Cr + *laser shock peening* | tensão local −30 a 50% | 0,50 | 4,4% |
| X29 | Soldagem por feixe de elétrons + ultrassom *phased array* | porosidade ≤ 0,1% | 0,40 | 3,6% |
| X31 | Tratamento térmico pós-solda + *shot peening* | tensão residual ≤ 15% do escoamento | 0,15 | 8,0% |
| X35 | Acumulador hidráulico + controle PID fuzzy | flutuação ≤ ±5% | 0,35 | 5,0% |

| Cadeia | Estratégia de bloqueio (Tabela 12 do artigo, resumo) |
|---|---|
| C1 X28 → X2 → X35 | Revestimento compósito contra permeação de H₂ + válvula de alívio em dois estágios |
| C2 X29 → X28 → X31 | Gêmeo digital dos parâmetros de soldagem + modificação nanocristalina da superfície |
| C3 X9 → X2 → X28 | Leito dessulfurizador + material com gradiente funcional resistente a H₂S |
| C4 X35 → X31 → X28 | Gestão da vida em fadiga + revestimento autorregenerativo |

*Fonte: Zhang et al. (2026), Tabelas 11 e 12 (resumo deste trabalho). Fatores na taxa — hipóteses deste trabalho.*

![Mitigação](../resultados/figuras/06_mitigacao.png)

| Cenário | R(40) | MTTF (anos) | ΔMTTF | B10 (anos) |
|---|---|---|---|---|
| *Base* | *0,542* | *65,3* | – | *6,9* |
| Alívio de tensões pós-solda (X31) | 0,569 | 71,0 | **+8,7%** | 7,5 |
| Amortecimento de pressão (X35) | 0,559 | 68,7 | +5,3% | 7,2 |
| Monitoramento H₂ (X2) | 0,558 | 68,6 | +5,1% | 7,2 |
| Controle H₂S (X9) | 0,558 | 68,6 | +5,1% | 7,2 |
| Tratamento térmico NbC (X4) | 0,557 | 68,3 | +4,6% | 7,2 |
| Revestimento anticorrosão (X28) | 0,557 | 68,3 | +4,6% | 7,2 |
| Soldagem de precisão (X29) | 0,554 | 67,7 | +3,7% | 7,1 |
| Cadeia C1 corrosão–permeação | 0,591 | 76,2 | +16,6% | 8,0 |
| Cadeia C2 defeitos de fabricação | 0,598 | 77,7 | +19,0% | 8,2 |
| Cadeia C3 ambiente–material | 0,591 | 76,0 | +16,4% | 8,0 |
| Cadeia C4 fadiga dinâmica | 0,603 | 79,1 | **+21,1%** | 8,3 |
| Abrangente (7 core) | **0,672** | **100,6** | **+54,0%** | **10,6** |

**Discussão.**
- **O ganho de cada medida depende de duas coisas:** a taxa do evento e o fator de redução. X31 é a melhor medida individual porque combina a maior taxa entre os 35 eventos com a redução mais forte (fator 0,15), retirando 8,0% de Λ. As demais medidas ficam entre 3,7% e 5,3%: elas retiram de 3,6% a 5,0% da taxa do sistema.
- **As cadeias valem pela soma.** No modelo independente, mitigar uma cadeia equivale a somar as reduções de taxa dos seus três eventos. Por isso, a melhor cadeia é a C4 (fadiga dinâmica: X35 + X31 + X28), que contém o X31. O ganho em MTTF (16 a 21%) é um pouco maior que a soma dos ganhos individuais, porque MTTF = 1/Λ é convexo.
- **O pacote abrangente aumenta o MTTF em 54%** (de 65 para 101 anos) e R(40) de 0,54 para 0,67. Em termos absolutos, porém, a vida B10 sobe só 3,7 anos (de 6,9 para 10,6). Mesmo com as 7 medidas, 10% dos tanques ainda falhariam antes de 11 anos sob a hipótese exponencial.
- **Depois da mitigação, o risco muda de lugar.** A participação dos core factors em Λ cai de 55,7% para 31,8%. As maiores taxas remanescentes passam a ser X1 (enriquecimento de inclusões, 7,5%), X28 e X4 (6,8% cada, já mitigados), X13 (5,7%) e X14 (5,2%). Esses eventos de composição do material (E10 e E1) seriam o próximo alvo, um aspecto que a seleção de core factors do artigo não cobre.
- **Limitação e conexão com a Etapa 5.** Neste modelo, mitigar X9 reduz apenas X9. Pelo DAG, porém, X9 é causa-raiz de X2, X28, X35 e X31, e sua mitigação poderia reduzir também esses descendentes. O modelo independente tende, portanto, a **subestimar** medidas sobre causas-raiz (X9, X29) e a **superestimar** medidas sobre efeitos terminais (X31). Quantificar esse efeito em cascata é o objetivo do trabalho futuro com o DAG.

---

## 7 Robustness

![Robustez](../resultados/figuras/07_robustez.png)

### 7.1 Cenário de entrada A × B

| | Cenário A | Cenário B |
|---|---|---|
| P(FAULT, 40) | 0,980 | 0,458 |
| MTTF / B10 (anos) | 10,2 / 1,1 | 65,3 / 6,9 |
| Top 5 FV | X33, X25, X14, X13, X1 | X31, X4, X28, X2, X35 |
| Core factors no top 7 FV | 2 | 7 |
| Participação dos core em Λ | 28,4% | 55,7% |
| Melhor medida individual | X9 | X31 |
| ΔMTTF da mitigação abrangente | +21,7% | +54,0% |

A ordem global das importâncias é parecida (Spearman = 0,920 entre os FV dos dois cenários), mas **o topo da lista muda completamente**. Com os FP publicados, nenhum dos cinco eventos mais importantes é um core factor, e as medidas propostas pelo artigo atingiriam apenas 28% da taxa do sistema. A coerência entre a análise probabilística e a seleção de fatores do próprio artigo só existe no cenário B.

### 7.2 Tempo de missão adotado

| T adotado (anos) | MTTF (anos) | B10 (anos) | R(40 anos) | ΔMTTF abrangente |
|---|---|---|---|---|
| 20 | 32,6 | 3,4 | 0,294 | +54,0% |
| 30 | 49,0 | 5,2 | 0,442 | +54,0% |
| **40** | **65,3** | **6,9** | **0,542** | **+54,0%** |
| 50 | 81,6 | 8,6 | 0,613 | +54,0% |
| 60 | 97,9 | 10,3 | 0,665 | +54,0% |

Como λᵢ = −ln(1 − FPᵢ)/T, todas as taxas escalam com 1/T. Por isso, MTTF e B10 são **proporcionais ao tempo de missão** (MTTF = 1,63 T), e os valores absolutos de vida dependem diretamente dessa hipótese. Por outro lado, **todas as ordenações** (importâncias, diagnóstico, mitigação) e **todos os ganhos relativos** (+54,0% para o pacote abrangente) são independentes de T. As conclusões comparativas do trabalho não dependem da escolha dos 40 anos.

### 7.3 Porta FAULT: OR determinística × Noisy-OR

| q | P(FAULT, 40) | MTTF equivalente (anos) | Spearman FV vs. q = 1 |
|---|---|---|---|
| 1,0 (OR) | 0,458 | 65,3 | 1,000 |
| 0,9 | 0,421 | 73,2 | 0,9999 |
| 0,8 | 0,382 | 83,1 | 0,9996 |
| 0,6 | 0,299 | 112,7 | 0,9996 |

Supor que todo modo de falha ativo leva à ruptura (porta OR, q = 1) é a hipótese **mais conservadora**. Se só uma fração q dos modos evoluir até a falha, por exemplo por detecção em inspeção, a probabilidade de falha cai e o MTTF equivalente sobe bastante. A ordem das importâncias, porém, praticamente não muda (Spearman ≥ 0,9996).

### 7.4 Incerteza nos fatores de mitigação

Cada fator foi sorteado uniformemente entre 50% e 150% do valor nominal (limitado a 0,95), em 5000 amostras independentes:

| Medida | Faixa do fator | ΔMTTF mediana | P5–P95 | Prob. de ser a melhor |
|---|---|---|---|---|
| Alívio de tensões pós-solda (X31) | 0,075–0,225 | 8,7% | 7,9–9,4% | **100%** |
| Amortecimento de pressão (X35) | 0,175–0,525 | 5,3% | 4,0–6,6% | 0% |
| Monitoramento H₂ (X2) | 0,200–0,600 | 5,1% | 3,5–6,7% | 0% |
| Controle H₂S (X9) | 0,150–0,450 | 5,0% | 4,0–6,1% | 0% |
| Tratamento térmico NbC (X4) | 0,250–0,750 | 4,7% | 2,5–6,9% | 0% |
| Revestimento anticorrosão (X28) | 0,250–0,750 | 4,7% | 2,5–6,9% | 0% |
| Soldagem de precisão (X29) | 0,200–0,600 | 3,8% | 2,6–4,9% | 0% |
| **Abrangente (7 core)** | – | **54,0%** | **45,1–63,8%** | – |

A liderança de X31 é robusta: mesmo com ±50% de incerteza nos fatores, o seu intervalo não se sobrepõe ao das demais medidas. As outras seis medidas têm intervalos muito sobrepostos, e a ordem entre elas **não é robusta**: ela depende das hipóteses sobre a eficácia de cada intervenção, que o artigo não quantifica. O ganho do pacote abrangente fica entre 45% e 64% em 90% das amostras.

---

## Síntese

1. **Dados.** Os FP da Tabela 4 do artigo não seguem a função de Onisawa. Com os FP recalculados (cenário B), os 7 eventos mais prováveis coincidem com os 7 core factors do artigo.
2. **FT → BN.** A BN reproduz exatamente a árvore de falhas (P(FAULT) = 0,458 em 40 anos).
3. **Tempo de missão.** Com T = 40 anos e lei exponencial: R(40) = 0,542, MTTF = 65,3 anos e B10 = 6,9 anos. Os valores absolutos são proporcionais a T; as conclusões comparativas não dependem dele.
4. **Análise qualitativa.** O tanque é estruturalmente um sistema em série: 35 cortes mínimos de ordem 1, sem redundância. Os 7 core factors são os 7 cortes mais prováveis e somam 55,7% da taxa de falha.
5. **Análise quantitativa.** Em série e com independência, todas as medidas de importância e o diagnóstico P(Xᵢ | FAULT) reproduzem a ordem dos FP, com X31 no topo. O diagnóstico ganha poder com evidência sobre o modo de falha: observado E4, X35 explica 69% da probabilidade.
6. **Estrutura causal.** A normalização do DEMATEL no artigo faz a série divergir. O recálculo mantém X28 como o fator mais proeminente e aponta X2 como a principal causa. O DAG resultante (6 arcos; causas-raiz X9 e X29; efeito terminal X31) é a base para incorporar dependências em trabalho futuro.
7. **Mitigação.** O alívio de tensões pós-solda (X31) é a melhor medida individual (+8,7% de MTTF), e de forma robusta. O pacote dos 7 core factors aumenta o MTTF em 54% (45–64%), mas a vida B10 sobe só 3,7 anos, e o risco remanescente se desloca para eventos de composição do material.
8. **Robustez.** As conclusões são estáveis em relação ao tempo de missão e à porta FAULT, e sensíveis à escolha dos FP (cenário A × B).

## Limitações

- **Lei exponencial.** A taxa de falha é constante, mas a fragilização por hidrogênio é um processo de degradação com taxa crescente. Os resultados são comparativos e não previsões absolutas de vida.
- **Interpretação dos FP.** Assume-se FPᵢ = P(evento até 40 anos); o artigo não define a base temporal.
- **Tempo de missão.** Os 40 anos vêm de Yan et al. (2014), para aço inoxidável austenítico, enquanto o tanque de exemplo do artigo é Tipo III (liner de alumínio com fibra de carbono).
- **Independência.** A BN não inclui as dependências causais entre os fatores (Etapa 5), o que tende a subestimar medidas sobre causas-raiz.
- **Fatores de mitigação.** São hipóteses de modelagem; a Etapa 7.4 mostra quais conclusões resistem a essa incerteza.

## Trabalhos futuros

- **Dependências causais na BN.** Quantificar os arcos do DAG da Etapa 5 (por exemplo, com Noisy-OR parametrizado pelo DEMATEL e calibrado para preservar os FP), como desenvolvido em [trabalho_futuro_noisy_or.md](trabalho_futuro_noisy_or.md).
- **Degradação.** Usar a distribuição de Weibull (β > 1) ou uma BN dinâmica (DBN) para representar a taxa de falha crescente.
- **Incerteza nos dados de entrada.** Propagar a incerteza dos números fuzzy do artigo até R(t) por Monte Carlo.
- **Atualização com dados de campo.** Atualizar as probabilidades com dados de inspeção, usando a capacidade de inferência diagnóstica mostrada na Etapa 4.2.

## Referências

- Bobbio, A., Portinale, L., Minichino, M., Ciancamerla, E. (2001). Improving the analysis of dependable systems by mapping fault trees into Bayesian networks. *Reliability Engineering & System Safety*, 71(3), 249–260.
- Khakzad, N., Khan, F., Amyotte, P. (2011). Safety analysis in process facilities: comparison of fault tree and Bayesian network approaches. *Reliability Engineering & System Safety*, 96(8), 925–932.
- Yan et al. (2014): referência [22] do artigo base; tempo de missão de 40 anos.
- Zhang, J., Li, C., Liu, S., Hou, Y., Li, Z., Wang, L. (2026). Risk analysis of hydrogen embrittlement failure in hydrogen storage tanks based on fuzzy fault tree–decision making trial and evaluation laboratory method. *Journal of Energy Storage*, 144, 119742. https://doi.org/10.1016/j.est.2025.119742
