# Análise bayesiana de fragilização por hidrogênio em tanques de armazenamento

**Rede Bayesiana para fragilização por hidrogênio (HE) em tanques de H₂**
Base: Zhang et al. (2026), *Journal of Energy Storage* 144, 119742 (FFTA–DEMATEL).
Configuração: cenário B (FP recalculados), T = 40 anos, taxas de falha constantes (exponencial), κ = 0,5·κ_max.

> Todos os números abaixo vêm de `python etapas/executar_tudo.py`. As tabelas completas estão em
> [`resultados/tabelas/`](../resultados/tabelas) e na planilha [`resultados/resultados.xlsx`](../resultados/resultados.xlsx);
> as saídas de texto de cada etapa estão em [`resultados/logs/`](../resultados/logs).
>
> Quando o texto diz **"Tabela N do artigo"**, trata-se da tabela de Zhang et al. (2026). As tabelas do artigo usadas aqui estão reproduzidas (dados numéricos) ou resumidas (textos) neste documento, sempre com a fonte indicada.

**Sumário:** [Etapa 0](#etapa-0--dados-de-entrada-consistência-da-tabela-4) · [Etapa 1](#etapa-1--da-árvore-de-falhas-para-a-rede-bayesiana) · [Etapa 2](#etapa-2--temporalização-rt-mttf-e-b10) · [Etapa 3](#etapa-3--inferência-no-modelo-independente) · [Etapa 4](#etapa-4--modelo-dependente-arcos-causais-do-dematel) · [Noisy-OR e calibração](#43-noisy-or-o-que-é-como-funciona-e-para-que-foi-usado) · [Etapa 5](#etapa-5--cenários-de-mitigação) · [Etapa 6](#etapa-6--robustez) · [Síntese](#síntese)

---

## Etapa 0 — Dados de entrada: consistência da Tabela 4

**Dados de entrada.** O artigo obtém, para cada um dos 35 eventos básicos, um escore de possibilidade (CFP) a partir das notas de 30 especialistas, agregadas como números fuzzy e depois "defuzzificadas". Em seguida, converte o CFP em probabilidade de falha (FP) pela função de Onisawa (Eq. 2 do artigo):

$$FP = 10^{-K}, \qquad K = \left[\frac{1-CFP}{CFP}\right]^{1/3}\times 2{,}301$$

As colunas CFP e "FP publicado" abaixo são da **Tabela 4 do artigo**. A última coluna é o FP recalculado neste trabalho com a Eq. 2. O grupo indica o nó intermediário da árvore (Fig. 4 do artigo) ao qual o evento pertence.

| Evento | Descrição | Grupo | CFP | FP publicado | FP pela Eq. 2 |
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

*Fonte: CFP e FP publicado — Zhang et al. (2026), Tabela 4. FP pela Eq. 2 — cálculo deste trabalho.*

**Resultado.** Os FP publicados na Tabela 4 não são reproduzidos pela função de Onisawa (Eq. 2) a partir dos CFP do próprio artigo. No exemplo do artigo (X1, CFP = 0,773), a Eq. 2 dá FP = 0,0296, enquanto a Tabela 4 traz 0,204. Este valor é próximo do que se obtém **sem** a raiz cúbica (0,211, Eq. 10). Como FP deve ser função crescente de CFP, a ordem dos dois deveria coincidir (Spearman = 1). Na Tabela 4, Spearman = 0,920, com **66 pares** de eventos em ordem invertida (por exemplo, X1 tem CFP maior que X13, mas FP menor).

| | Cenário A (Tabela 4) | Cenário B (Onisawa) |
|---|---|---|
| Σ FP | 3,602 | 0,602 |
| P(FAULT) em 40 anos | **0,980** | **0,458** |
| Top 7 por FP ∩ core factors do DEMATEL | 2/7 | **7/7** |

![FP nos cenários A e B](../resultados/figuras/00_FP_cenarios_A_B.png)

**Discussão.** Com os FP recalculados (cenário B), os sete eventos mais prováveis são **exatamente** os sete *core factors* que o artigo escolheu para o DEMATEL (X2, X4, X9, X28, X29, X31, X35). Na Tabela 4 publicada, apenas dois deles aparecem entre os sete mais prováveis. Isso sugere que o artigo fez a seleção a partir dos CFP (ou de FP calculados corretamente) e que a Tabela 4 tem um erro de cálculo ou de transcrição. O cenário A também leva a P(FAULT) ≈ 98% em 40 anos, o que não é plausível para um vaso de pressão certificado. Por esses dois motivos, o cenário B é o principal, e o cenário A é mantido como teste de robustez (Etapa 6).

---

## Etapa 1 — Da árvore de falhas para a Rede Bayesiana

**Estrutura usada.** A árvore de falhas da **Fig. 4 do artigo** foi convertida nó a nó. Cada evento virou um nó binário {ok, falha}, e cada porta OR virou uma tabela de probabilidade condicional (CPT) determinística: o nó falha se pelo menos um dos filhos falhar.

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

*Fonte: estrutura da árvore de falhas — Zhang et al. (2026), Fig. 4 e Tabela 1.*

**Resultado.** A rede tem 47 nós (35 eventos básicos, 11 intermediários e o topo FAULT) e 46 arcos, com portas OR determinísticas. A probabilidade obtida pela BN, P(FAULT) = 0,458058, coincide com a solução analítica 1 − Π(1 − FPᵢ) até a 6ª casa decimal. Isso valida o mapeamento.

![Estrutura da BN](../resultados/figuras/01_estrutura_BN.png)

| Nó | Descrição | P(falha, 40 anos) |
|---|---|---|
| E2 | Hydrogen-induced cracking | 0,190 |
| E3 | Stress-dominated failure | 0,162 |
| E1 | Hydrogen bubble formation | 0,145 |
| E4 | Cyclic loading / thermal stress | 0,066 |

**Discussão.** O trincamento induzido por hidrogênio (E2) é o modo de falha intermediário mais provável. Isso se deve mais ao **número** de eventos do ramo (18 eventos básicos: E5 + E10 + E11) do que a algum evento muito provável. Já o ramo de tensões (E3) concentra eventos individualmente mais prováveis (X28, X29, X31).

---

## Etapa 2 — Temporalização: R(t), MTTF e B10

| Métrica | Cenário A | Cenário B |
|---|---|---|
| Λ (falhas/ano) | 0,0979 | 0,0153 |
| R(40) | 0,020 | 0,542 |
| MTTF (anos) | 10,2 | **65,3** |
| B10 (anos) | 1,1 | **6,9** |

![R(t) nos cenários A e B](../resultados/figuras/02_R_t_cenarios.png)

Contribuição de cada ramo para a taxa do sistema (cenário B): E2 34,4% · E3 28,8% · E1 25,5% · E4 11,2%.

![Contribuição dos ramos](../resultados/figuras/02_contribuicao_ramos.png)

**Discussão.** No cenário B, o MTTF (65 anos) é maior que a vida de projeto (40 anos), mas a vida B10 é de apenas 6,9 anos: 10% dos tanques falhariam por HE antes de 7 anos. Isso decorre da hipótese exponencial, em que a taxa é constante e as falhas ocorrem desde o início da operação. A fragilização por hidrogênio é um processo de degradação acumulativa, com taxa crescente. Um modelo Weibull com β > 1 deslocaria as falhas para o fim da vida e aumentaria o B10. Por isso, os valores absolutos devem ser lidos de forma **comparativa**. A validação mostra R(t) analítico = R(t) da BN em t = 5, 10, 20 e 40 anos.

---

## Etapa 3 — Inferência no modelo independente

![Diagnóstico e FV](../resultados/figuras/03_diagnostico_e_FV.png)

**Inferência diagnóstica.** Dado que o tanque falhou, as causas mais prováveis são X31 (tensão residual de soldagem, 12,2%), X4 e X28 (11,5% cada), X2 (10,5%) e X35 (10,1%). Essa inferência "de trás para frente" é a principal vantagem da BN sobre a árvore de falhas, que só calcula no sentido causa → efeito.

**Medidas de importância.** No modelo independente com portas OR:
- a ordem de Fussell-Vesely é **idêntica** à de CFP (Spearman ρ = 1,000);
- o RAW é o mesmo para todos os eventos (2,18 = 1/P(FAULT));
- o Birnbaum varia muito pouco (0,543 a 0,574).

Esses resultados são esperados: com independência e portas OR, a BN não acrescenta informação de priorização além da árvore de falhas. Eles servem de **linha de base** para a Etapa 4.

**Probabilidade × centralidade.** A correlação entre FV e a centralidade (R+C) do DEMATEL entre os 7 core factors é fraca e não significativa (ρ = 0,14; p = 0,76). As duas medidas respondem a perguntas diferentes. A probabilidade mede **quão frequente** é o evento; a centralidade mede **quão conectado** ele está a outros eventos. Por exemplo, X28 é o fator mais central no DEMATEL, mas é apenas o 2º/3º mais provável, enquanto X31 é o mais provável e tem centralidade intermediária. Essa diferença justifica incluir as dependências na rede.

---

## Etapa 4 — Modelo dependente (arcos causais do DEMATEL)

### 4.1 Recálculo do DEMATEL

**Como o DEMATEL funciona.** Os especialistas dão notas para "quanto o fator i influencia o fator j". Essas notas formam a matriz de influência direta **Z**. O DEMATEL então:
1. normaliza a matriz: X = Z / s;
2. soma as influências diretas e indiretas, ou seja, a influência que passa por outros fatores (X² = caminhos de 2 passos, X³ = de 3 passos…), obtendo a matriz total **T = X + X² + X³ + … = X (I − X)⁻¹**;
3. calcula, para cada fator, **R** = soma da linha de T (quanto ele *influencia*) e **C** = soma da coluna (quanto ele *é influenciado*);
4. calcula a **centralidade R + C** (quão envolvido o fator está no sistema) e a **causalidade R − C**. Se R − C > 0, o fator é uma *causa*; se R − C < 0, é um *efeito*.

A matriz de partida é a **Tabela 7 do artigo** (matriz de valores "crisp" após a defuzzificação):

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

*Fonte: matriz Z — Zhang et al. (2026), Tabela 7. Somas — cálculo deste trabalho.*

**O problema da normalização.** O artigo afirma que a maior soma de linha é 3,0 e usa s = 3,0 (Seção 3.2.3; a Tabela 8 do artigo é Z/3). Somando a própria Tabela 7, porém, a maior soma de linha e de coluna é **3,42** (linha e coluna de X28). A regra padrão do DEMATEL é usar s = maior soma justamente para garantir que a série X + X² + X³ + … convirja. A convergência exige que o raio espectral de X (o maior autovalor em módulo) seja menor que 1:

| Normalização | Raio espectral de X | Série converge? |
|---|---|---|
| s = 3,0 (artigo) | **1,0048** | **Não**: a fórmula X(I − X)⁻¹ dá valores negativos, sem significado |
| s = 3,42 (padrão, usada aqui) | 0,8814 | Sim |

Portanto, os valores da **Tabela 9 do artigo não podem ser obtidos a partir da Tabela 7** com o procedimento descrito. Outro sinal da inconsistência: por definição, ΣR = ΣC (as duas somam todos os elementos de T), mas na Tabela 9 do artigo ΣR = 14,07 e ΣC = 12,09. No recálculo, ΣR = ΣC = 51,83.

**Comparação completa (R, C, R+C, R−C).** Valores recalculados com s = 3,42 e valores da **Tabela 9 do artigo**, ordenados pela centralidade recalculada:

| Fator | R recalc. | C recalc. | R+C recalc. | R−C recalc. | R artigo | C artigo | R+C artigo | R−C artigo |
|---|---|---|---|---|---|---|---|---|
| X28 | 8,18 | 8,27 | **16,45** | −0,08 | 3,02 | 1,30 | **4,32** | **+1,72** |
| X31 | 7,59 | 7,79 | 15,38 | −0,20 | 1,68 | 1,76 | 3,44 | −0,08 |
| X35 | 7,55 | 7,66 | 15,21 | −0,11 | 1,95 | 1,94 | 3,89 | +0,01 |
| X2 | 8,21 | 6,84 | 15,05 | **+1,36** | 2,48 | 1,55 | 4,03 | +0,93 |
| X9 | 7,12 | 7,82 | 14,94 | −0,70 | 1,82 | 2,10 | 3,92 | −0,28 |
| X4 | 6,61 | 6,90 | 13,51 | −0,28 | 1,72 | 1,86 | 3,58 | −0,14 |
| X29 | 6,57 | 6,56 | 13,13 | +0,01 | 1,40 | 1,58 | 2,98 | −0,18 |
| **Soma** | **51,83** | **51,83** | | | **14,07** | **12,09** | | |

*Fonte: colunas "artigo" — Zhang et al. (2026), Tabela 9. Colunas "recalc." — cálculo deste trabalho (tabela completa em [`04_dematel_recalculado.csv`](../resultados/tabelas/04_dematel_recalculado.csv)).*

**Por que os valores recalculados são bem maiores?** Com s = 3,42, o raio espectral (0,88) é próximo de 1. Então as influências indiretas (X², X³, …) decaem devagar e se acumulam, e T fica "cheia". A escala absoluta de R e C não tem interpretação física; o que importa são a **ordem** da centralidade e o **sinal** da causalidade.

**Discussão.** A escala de R+C muda, mas **X28 continua sendo o fator mais central**, o que confirma a conclusão do artigo. O que muda é o papel causal. No recálculo, **X2 (concentração excessiva de H₂) é a principal causa** (R−C = +1,36): X2 influencia muito (R = 8,21, o maior) e é pouco influenciado (C = 6,84, o 2º menor). Já X28 passa a ser levemente um efeito (−0,08), porque é tão influenciado (C = 8,27, o maior) quanto influencia (R = 8,18). No artigo, X28 tem C = 1,30, o menor de todos, o que é incompatível com a coluna de X28 na Tabela 7, cuja soma (3,42) é a maior. No artigo, X28 era a causa dominante (+1,72). Fisicamente, o recálculo também é coerente: o excesso de hidrogênio no vaso é o agente primário da fragilização e favorece a concentração de tensões em defeitos de corrosão.

### 4.2 Arcos acíclicos

O artigo resume as relações entre os core factors em quatro cadeias causais (**Tabela 10 do artigo**; mecanismos resumidos aqui):

| Cadeia | Eventos | Mecanismo (resumo) |
|---|---|---|
| C1 — Corrosão–permeação de H₂ | X28 → X2 → X35 | Defeitos de corrosão concentram tensões e facilitam a entrada de H₂; o excesso de H₂ fragiliza o material; flutuações de pressão aceleram a migração do hidrogênio. |
| C2 — Propagação de defeitos de fabricação | X29 → X28 → X31 | Defeitos de soldagem iniciam corrosão localizada; a corrosão agrava a concentração de tensões; a tensão residual acelera o crescimento de trincas. |
| C3 — Interação ambiente–material | X9 → X2 → X28 | O H₂S gera hidrogênio ativo e aumenta a solubilidade de H₂; o excesso de H₂ enfraquece os contornos de grão e favorece a expansão dos defeitos de corrosão. |
| C4 — Fadiga por carregamento dinâmico | X35 → X31 → X28 | Flutuações de pressão geram tensões alternadas; com a tensão residual de soldagem, nucleiam trincas de fadiga, cuja ponta acumula hidrogênio. |

*Fonte: Zhang et al. (2026), Tabela 10 (resumo deste trabalho).*

Uma BN precisa ser um grafo **acíclico**, mas as cadeias da Tabela 10 contêm dois ciclos (X28 ↔ X2 e X28 ↔ X31). Em cada par, foi mantido o arco que sai do fator de maior R−C. Com os valores recalculados, saem X28→X2 e X31→X28. **Com os valores do artigo, sairia X2→X28**: o recálculo inverte o sentido desse par. Arcos mantidos: X9→X2, X2→X35, X2→X28, X29→X28, X28→X31, X35→X31.

![BN dependente](../resultados/figuras/04_estrutura_BN_dependente.png)

### 4.3 Noisy-OR: o que é, como funciona e para que foi usado

#### O problema que o Noisy-OR resolve

Numa Rede Bayesiana, cada nó precisa de uma **tabela de probabilidade condicional (CPT)**, que dá P(nó = falha) para **cada combinação** de estados dos pais. Com k pais binários são 2ᵏ combinações: 4 linhas para 2 pais, 128 para 7, 2048 para 11 (como E10). Preencher essas tabelas exige dados ou opinião de especialistas que normalmente não existem. Além disso, o DEMATEL fornece **intensidades de influência** (números entre 0 e 1), e não probabilidades condicionais.

#### O que é

O **Noisy-OR** ("OU ruidoso") é um modelo que gera a CPT inteira a partir de poucos parâmetros (Pearl, 1988; Henrion, 1989). A ideia é intuitiva:

- cada pai *j* em falha tem uma chance **q_j** de causar a falha do filho, de forma **independente** dos outros pais;
- além disso, existe uma chance **ℓ** (o *leak*, "vazamento") de o filho falhar **por conta própria**, por causas que não estão modeladas como pais;
- o filho só fica "ok" se **nenhuma** dessas causas tiver efeito.

$$P(X_i = \text{falha} \mid \text{pais}) = 1 - (1-\ell_i)\prod_{j\,\in\,\text{pais em falha}} (1-q_{ij})$$

Com isso, um nó com k pais precisa de apenas **k + 1 parâmetros** em vez de 2ᵏ.

Há três casos particulares úteis:
- q_j = 1 e ℓ = 0 → **porta OR determinística** (a da árvore de falhas);
- q_j = 0 → o pai não tem efeito nenhum;
- 0 < q_j < 1 → o pai **aumenta** a chance de falha do filho, sem garanti-la. É uma relação causal "probabilística".

#### Exemplo: a CPT de X28 no modelo

X28 (concentração de tensões por corrosão) tem dois pais causais: X29 (defeitos de fabricação), com q = 0,291, e X2 (excesso de H₂), com q = 0,338. O *leak* calibrado é ℓ = 0,027.

| X29 | X2 | P(X28 = falha \| pais) | Cálculo |
|---|---|---|---|
| ok | ok | **0,027** | só a causa própria: ℓ |
| ok | falha | 0,356 | 1 − (1 − 0,027)(1 − 0,338) |
| falha | ok | 0,310 | 1 − (1 − 0,027)(1 − 0,291) |
| falha | falha | **0,543** | 1 − (1 − 0,027)(1 − 0,291)(1 − 0,338) |

Sem nenhum pai em falha, a chance de X28 falhar em 40 anos é de 2,7%. Se X2 falhar, ela sobe para 35,6%; se X2 e X29 falharem, para 54,3%.

#### Para que o Noisy-OR foi usado neste trabalho

A mesma função (`cpt_noisy_or` em [`src/hebn/rede.py`](../src/hebn/rede.py)) é usada em três lugares:

| Uso | Parâmetros | Objetivo |
|---|---|---|
| Portas da árvore de falhas (E1…E11, FAULT) | q = 1, ℓ = 0 | Reproduzir exatamente a lógica OR do artigo (Etapa 1) |
| **Arcos causais entre core factors** | q_ij = κ · t̂_ij, ℓ calibrado | **Transformar as influências do DEMATEL em probabilidades condicionais** (Etapa 4) |
| Porta FAULT na análise de robustez | q = 0,6 a 0,9 | Testar a hipótese de que todo modo de falha leva à ruptura (Etapa 6) |

No segundo uso, que é o central, a probabilidade de causação é **q_ij = κ · t̂_ij**:
- **t̂_ij** é o elemento da matriz total T do DEMATEL (influência de i sobre j) dividido pelo maior elemento fora da diagonal. Fica entre 0 e 1, e a influência mais forte vale 1. É a **força relativa** de cada arco, dada pelos especialistas. Valores usados: X9→X2 = 0,77; X2→X35 = 0,98; X2→X28 = 0,96; X29→X28 = 0,83; X28→X31 = 0,98; X35→X31 = 0,88.
- **κ** é um fator de escala único que converte "força relativa" em "probabilidade de causação". O DEMATEL não fornece essa escala, por isso κ é tratado por sensibilidade (Etapa 6).

O Noisy-OR foi escolhido por quatro motivos:
1. É **coerente com a árvore**, que já é toda OR. A porta OR é um caso particular dele.
2. Precisa de **poucos parâmetros**: um por arco (que vem do DEMATEL) e um *leak* por nó.
3. É **monótono**: mais pais em falha nunca diminuem a probabilidade do filho, o que é fisicamente esperado.
4. Os parâmetros têm **interpretação direta** ("probabilidade de X2 causar X28").

#### O que é a calibração do *leak*

Ao acrescentar pais a um nó, a sua probabilidade marginal **aumenta**, porque agora ele pode falhar por conta própria **ou** por causa dos pais. Se o *leak* fosse simplesmente igual ao FP original, as marginais em 40 anos ficariam bem acima dos dados do artigo:

| Nó | FP (dado) | P(falha) sem calibrar (ℓ = FP) | Aumento |
|---|---|---|---|
| X2 | 0,0482 | 0,0587 | +22% |
| X35 | 0,0460 | 0,0654 | +42% |
| X28 | 0,0528 | 0,0814 | +54% |
| X31 | 0,0559 | 0,1005 | +80% |

Nesse caso, o modelo dependente teria **mais risco total** que o independente, e não daria para separar o efeito da **dependência** do efeito de **probabilidades maiores**. A calibração resolve isso: para cada filho, em ordem topológica (X2, X35, X28, X31), procura-se numericamente (método de Brent) o valor de ℓᵢ que faz a marginal voltar a ser **exatamente** FPᵢ em t = 40 anos. Com isso:

- os dois modelos (independente e dependente) têm **as mesmas probabilidades individuais** para os 35 eventos, e toda diferença entre eles vem **só da estrutura de dependência**;
- o *leak* passa a ter um significado físico: é a **parcela intrínseca** da probabilidade do evento, a que não é explicada pelas causas a montante;
- existe um **κ máximo**: se κ for grande demais, só os pais já levam a marginal acima de FP, e ℓ teria de ser negativo, o que é impossível. O valor é κ_max = 0,70 no cenário B (0,49 no A). O modelo principal usa κ = 0,5·κ_max = 0,35;
- para avaliar o modelo em outros tempos t, o *leak* é convertido numa taxa intrínseca λ°ᵢ = −ln(1 − ℓᵢ)/40 (Etapa 2). As marginais coincidem com FP exatamente em t = 40.

Com κ = 0,35, a parcela **intrínseca** da probabilidade de cada filho é:

| X2 | X35 | X28 | X31 |
|---|---|---|---|
| 78% | 65% | 51% | 45% |

Quanto mais a jusante na cadeia causal, maior a parte da probabilidade que vem das causas a montante. X31, o último elo, recebe mais da metade de sua probabilidade de X28 e X35. Essa decomposição explica os resultados da mitigação (Etapa 5).

#### O artigo base faz isso?

**Não.** O Noisy-OR, a calibração do *leak* e a própria Rede Bayesiana são **contribuições deste trabalho**. No artigo:

- a FFTA calcula a probabilidade do evento topo **assumindo independência** entre os eventos básicos. Os autores reconhecem essa simplificação na Seção 3.1.1 e citam o forte acoplamento entre os fatores como motivação para usar o DEMATEL;
- o DEMATEL é usado **em separado**, para ordenar os fatores (centralidade e causalidade) e descrever as cadeias causais de forma **qualitativa** (Tabelas 9 e 10 e Fig. 7). As influências do DEMATEL **não alteram nenhuma probabilidade** da árvore;
- não há tabelas de probabilidade condicional, inferência diagnóstica nem dimensão temporal. Nas limitações, os próprios autores apontam que as correlações dependentes do tempo entre os fatores não foram consideradas.

Ou seja, o artigo **identifica** as dependências, mas não as **quantifica** em termos de probabilidade. Este trabalho fecha essa lacuna: o Noisy-OR transforma a matriz do DEMATEL em probabilidades condicionais, e a calibração garante que a comparação com o modelo independente do artigo seja justa. É o que permite calcular, por exemplo, que a falha de X2 multiplica por 6,9 a probabilidade de X28 (Seção 4.5), ou que mitigar X31 rende metade do que o modelo independente sugere (Etapa 5).

O uso do Noisy-OR para converter árvores de falhas em Redes Bayesianas e para representar relações causais incertas é consolidado na literatura de confiabilidade (Bobbio et al., 2001; Khakzad et al., 2011). A novidade aqui está em **parametrizá-lo com o DEMATEL** e em **calibrar o leak para preservar as marginais**.

### 4.4 Confiabilidade: independente × dependente

| | Independente | Dependente |
|---|---|---|
| R(40) | 0,542 | 0,591 |
| MTTF (anos) | 65,3 | 76,1 |
| B10 (anos) | 6,9 | 8,0 |

![R(t) independente × dependente](../resultados/figuras/04_R_t_independente_vs_dependente.png)

**Discussão.** À primeira vista é contraintuitivo que o modelo com dependências dê uma confiabilidade **maior**. Como as marginais foram mantidas iguais, a correlação positiva faz as falhas acontecerem **juntas, nos mesmos cenários**. Numa porta OR, basta uma falha para derrubar o sistema, e falhas concentradas em menos cenários reduzem P(união). Portanto, ignorar a dependência é **conservador** para o evento topo. O efeito relevante da dependência está na inferência condicional e na mitigação, mostradas a seguir.

### 4.5 Propagação condicional

![Propagação condicional](../resultados/figuras/04_propagacao_condicional.png)

A figura mostra quantas vezes a probabilidade de falha de um fator (coluna) aumenta quando se observa a falha de outro (linha):
- uma falha de **X2** multiplica por **7,9** a probabilidade de X35 e por **6,9** a de X28;
- uma falha de **X28** multiplica por **7,0** a de X31;
- a evidência também se propaga **no sentido diagnóstico**: observar X31 em falha aumenta 7,0× a probabilidade de X28;
- **X29** e **X9** são independentes entre si e de X2/X35 (razão 1,00), pois só se ligam por descendentes comuns (d-separação).

| Caminho (Tabela 10) | P(fim) | P(fim \| início = falha) | Razão |
|---|---|---|---|
| C1 corrosão–permeação (X28 → X35) | 0,046 | 0,141 | 3,1× |
| C2 defeitos de fabricação (X29 → X31) | 0,056 | 0,145 | 2,6× |
| C3 ambiente–material (X9 → X28) | 0,053 | 0,134 | 2,5× |
| C4 fadiga dinâmica (X35 → X28) | 0,053 | 0,162 | 3,1× |

No modelo dependente, o RAW dos core factors sobe de 2,18 para 2,45, e P(Xᵢ | FAULT) aumenta cerca de 12% para todos eles. Isso quantifica numericamente o "acoplamento" que o artigo descreve de forma qualitativa.

---

## Etapa 5 — Cenários de mitigação

**Medidas do artigo e como foram modeladas.** O artigo propõe medidas para cada core factor (**Tabela 11 do artigo**) e para bloquear cada cadeia causal (**Tabela 12 do artigo**), mas não calcula o efeito delas no risco. Aqui, cada medida é representada por um **fator multiplicativo na taxa de falha** do evento mitigado. Os fatores são hipóteses de modelagem, escolhidas com base nas reduções físicas que o próprio artigo cita.

| Evento | Medida proposta (Tabela 11 do artigo, resumo) | Redução citada no artigo | Fator na taxa (hipótese) |
|---|---|---|---|
| X2 | Sensores de H₂ com alívio automático + materiais "armadilha" de hidrogênio no liner | concentração local −40 a 60% | 0,40 |
| X4 | Envelhecimento em duas etapas + microligas (Nb, V) | carbonetos ≤ 200 nm | 0,50 |
| X9 | Filtração em múltiplos estágios (peneiras moleculares + carvão ativado) + vedação dupla | remoção de H₂S ≥ 99,9% | 0,30 |
| X28 | Revestimento amorfo Al-Si-Cr + *laser shock peening* | tensão local −30 a 50% | 0,50 |
| X29 | Soldagem por feixe de elétrons a vácuo + ultrassom *phased array* com IA | porosidade ≤ 0,1%; detecção ≥ 99,5% | 0,40 |
| X31 | Tratamento térmico pós-solda + *shot peening* | tensão residual ≤ 15% do limite de escoamento | 0,15 |
| X35 | Acumulador hidráulico + controle PID fuzzy | flutuação de pressão ≤ ±5% | 0,35 |

| Cadeia | Estratégia de bloqueio (Tabela 12 do artigo, resumo) |
|---|---|
| C1 X28 → X2 → X35 | Revestimento compósito que reduz a permeação de H₂ + válvula de alívio em dois estágios |
| C2 X29 → X28 → X31 | Controle dos parâmetros de soldagem por gêmeo digital + modificação nanocristalina da superfície da solda |
| C3 X9 → X2 → X28 | Leito dessulfurizador antes do armazenamento + material com gradiente funcional resistente a H₂S |
| C4 X35 → X31 → X28 | Gestão da vida em fadiga (contagem *rainflow*) + revestimento autorregenerativo |

*Fonte: medidas e reduções — Zhang et al. (2026), Tabelas 11 e 12 (resumo deste trabalho). Fatores na taxa — hipóteses deste trabalho ([`05_fatores_mitigacao.csv`](../resultados/tabelas/05_fatores_mitigacao.csv)).*

Nos cenários "por cadeia", aplicam-se juntos os fatores dos três eventos da cadeia. No "abrangente", aplicam-se os fatores dos 7 core factors. No modelo independente, o fator multiplica a taxa λᵢ do evento. No modelo dependente, multiplica só a **taxa intrínseca** λ°ᵢ (o *leak*) dos nós filhos, e a redução se propaga automaticamente aos descendentes pelos arcos Noisy-OR.

![Ganho de MTTF por cenário](../resultados/figuras/05_mitigacao_ganho_MTTF.png)

| Cenário | ΔMTTF ind (%) | ΔMTTF dep (%) | Dep − Ind (p.p.) |
|---|---|---|---|
| Controle H₂S (X9) | 5,1 | **5,9** | +0,9 |
| Tratamento térmico NbC (X4) | 4,6 | 5,4 | +0,8 |
| Monitoramento H₂ (X2) | 5,1 | 4,6 | −0,5 |
| Soldagem de precisão (X29) | 3,7 | 4,4 | +0,6 |
| Alívio de tensões pós-solda (X31) | **8,7** | 4,3 | **−4,4** |
| Amortecimento de pressão (X35) | 5,3 | 3,9 | −1,4 |
| Revestimento anticorrosão (X28) | 4,6 | 2,7 | −2,0 |
| Cadeia C1 corrosão–permeação | 16,6 | 12,0 | −4,6 |
| Cadeia C2 defeitos de fabricação | 19,0 | 12,2 | −6,9 |
| Cadeia C3 ambiente–material | 16,4 | **14,4** | −2,0 |
| Cadeia C4 fadiga dinâmica | **21,1** | 11,6 | −9,4 |
| Abrangente (7 core) | 54,0 | 42,4 | −11,7 |

![R(t) base × mitigação abrangente](../resultados/figuras/05_R_t_mitigacao_abrangente.png)

**Discussão — a priorização muda quando se consideram as dependências.**

1. **Causas-raiz ganham importância.** X9 (H₂S) e X29 (defeitos de soldagem) não têm pais causais. Mitigá-los reduz também a probabilidade dos descendentes (X2, X28, X35, X31). Por isso, rendem **mais** no modelo dependente. O controle de H₂S passa a ser a melhor medida individual. O caso de X4 é diferente: ele está fora do subgrafo causal, e seu ganho relativo maior no modelo dependente vem só do MTTF de base mais alto. A mesma redução de taxa rende mais anos quando a taxa total do sistema é menor.
2. **Mitigar efeitos rende menos do que parece.** No modelo independente, o alívio de tensões pós-solda (X31) é de longe a melhor medida individual (+8,7%). No dependente, cai para +4,3%. Mais da metade da probabilidade de X31 vem de X28 e X35, e o tratamento térmico só atua na parcela intrínseca. O mesmo vale para X28 e X35.
3. **A melhor cadeia muda.** No modelo independente, a cadeia C4 (fadiga dinâmica) é a melhor (+21,1%). No dependente, é a C3 (ambiente–material: X9 → X2 → X28, +14,4%), justamente a cadeia que começa numa causa-raiz.
4. **O pacote abrangente rende menos no modelo dependente** (+42% contra +54%). O modelo independente **superestima** o benefício das medidas aplicadas a nós de efeito, porque conta duas vezes a redução de risco que, na realidade, vem das causas a montante.

**Implicação prática.** Os recursos de prevenção devem ir primeiro para as **fontes** do acoplamento: a qualidade do gás (H₂S, X9), o controle da concentração de H₂ (X2) e a qualidade da soldagem (X29). Medidas sobre os sintomas mecânicos (X28, X31, X35) vêm depois. Isso concorda com a leitura causal do DEMATEL e acrescenta a ela uma **quantificação** em anos de vida.

> Os fatores de redução das taxas (0,15 a 0,50) são **hipóteses de modelagem** baseadas nas medidas das Tabelas 11–12 do artigo. As conclusões mais robustas são a **ordem** e o **sinal** de "Dep − Ind", não os valores absolutos.

---

## Etapa 6 — Robustez

### Cenário A × B

| | Cenário A | Cenário B |
|---|---|---|
| P(FAULT, 40) | 0,980 | 0,458 |
| MTTF ind / dep (anos) | 10,2 / 10,8 | 65,3 / 76,1 |
| ΔMTTF mitigação abrangente (dep) | 1,9 anos | 32,2 anos |
| Top 5 FV | X33, X25, X14, X13, X1 | X31, X4, X28, X2, X35 |

Com os FP publicados, os eventos mais importantes **não incluem nenhum core factor**. Nesse caso, a mitigação proposta pelo próprio artigo teria efeito marginal (+1,9 anos). Esse resultado reforça a inconsistência da Tabela 4 e a escolha do cenário B.

### Força das dependências (κ)

| κ/κ_max | R(40) | MTTF | P(X28 \| X2 = falha) | P(X31 \| X28 = falha) | ΔMTTF mitigando X2 |
|---|---|---|---|---|---|
| 0,25 | 0,566 | 70,3 | 0,207 | 0,215 | 4,84% |
| 0,50 | 0,591 | 76,1 | 0,363 | 0,390 | 4,56% |
| 0,75 | 0,617 | 82,7 | 0,522 | 0,583 | 4,21% |
| 1,00 | 0,641 | 89,8 | 0,684 | 0,776 | 3,76% |
| *independente* | 0,542 | 65,3 | 0,053 | 0,056 | 5,08% |

Todas as tendências são **monótonas** em κ. Quanto mais forte o acoplamento, maior a confiabilidade do sistema (efeito de concentração da Etapa 4.4), mais forte a propagação condicional e menor o ganho de mitigar só a parcela intrínseca de X2. As conclusões qualitativas não dependem do valor exato de κ, que os dados do artigo não permitem identificar.

### Porta FAULT: OR × Noisy-OR

| q | P(FAULT, 40) | MTTF equivalente (anos) |
|---|---|---|
| 1,0 (OR) | 0,458 | 65,3 |
| 0,9 | 0,421 | 73,2 |
| 0,8 | 0,382 | 83,1 |
| 0,6 | 0,299 | 112,7 |

Considerar que todo modo de falha intermediário leva à ruptura do tanque (OR determinística) é a hipótese **mais conservadora**. Se só uma fração dos modos ativos evoluir até a falha (por exemplo, por inspeção e detecção a tempo), a confiabilidade estimada sobe bastante.

---

## Síntese

1. A Tabela 4 do artigo não é consistente com a Eq. 2. Com os FP recalculados, os 7 eventos mais prováveis coincidem com os 7 core factors.
2. A BN reproduz exatamente a árvore de falhas (validação) e acrescenta a **inferência diagnóstica**: X31, X4 e X28 são as causas mais prováveis dada a falha.
3. Para o cenário B, em 40 anos: R = 0,542, MTTF = 65,3 anos e B10 = 6,9 anos (hipótese exponencial).
4. A normalização do artigo (s = 3,0) faz a série do DEMATEL divergir (raio espectral 1,0048), e a Tabela 9 não é reproduzível. O DEMATEL recalculado (s = 3,42) mantém X28 como fator mais central, mas aponta **X2 como principal causa**, invertendo o arco X28 ↔ X2.
5. O **Noisy-OR com leak calibrado**, contribuição deste trabalho que não existe no artigo, transforma as influências do DEMATEL em probabilidades condicionais e mantém as probabilidades individuais do artigo. Assim, a comparação com o modelo independente isola só o efeito da dependência.
6. Com as dependências, a falha de uma causa aumenta de 2,5 a 8 vezes a probabilidade dos seus efeitos. Para o evento topo, ignorar a dependência é conservador.
7. **A priorização da mitigação muda**: as causas-raiz (X9, X29) ganham peso, as medidas sobre efeitos (X31, X28, X35) perdem, e o modelo independente superestima o ganho do pacote abrangente (54% contra 42%).

## Limitações

- **Exponencial**: taxa de falha constante. A HE é um processo de degradação (taxa crescente). Os resultados são comparativos, não previsões absolutas de vida.
- **Interpretação dos FP**: assume-se FPᵢ = P(evento até 40 anos), mas o artigo não define a base temporal.
- **40 anos**: é a referência de Yan et al. (2014) para aço inoxidável austenítico, enquanto o tanque de exemplo do artigo é Tipo III.
- **Fatores de mitigação**: são hipóteses de modelagem.
- **Dependências**: foram modeladas apenas entre os 7 core factors. A força (κ) não é identificável pelos dados e foi tratada por sensibilidade.

## Trabalhos futuros sugeridos

- Distribuição Weibull (β > 1) ou BN dinâmica (DBN) para representar a degradação.
- Incerteza nos FP propagada por Monte Carlo a partir dos números fuzzy trapezoidais do artigo.
- Atualização bayesiana com dados de inspeção (evidência parcial em nós intermediários).

## Referências

- Bobbio, A., Portinale, L., Minichino, M., Ciancamerla, E. (2001). Improving the analysis of dependable systems by mapping fault trees into Bayesian networks. *Reliability Engineering & System Safety*, 71(3), 249–260.
- Henrion, M. (1989). Some practical issues in constructing belief networks. In *Uncertainty in Artificial Intelligence 3*, 161–173. North-Holland.
- Khakzad, N., Khan, F., Amyotte, P. (2011). Safety analysis in process facilities: comparison of fault tree and Bayesian network approaches. *Reliability Engineering & System Safety*, 96(8), 925–932.
- Pearl, J. (1988). *Probabilistic Reasoning in Intelligent Systems: Networks of Plausible Inference*. Morgan Kaufmann.
- Zhang, J., Li, C., Liu, S., Hou, Y., Li, Z., Wang, L. (2026). Risk analysis of hydrogen embrittlement failure in hydrogen storage tanks based on fuzzy fault tree–decision making trial and evaluation laboratory method. *Journal of Energy Storage*, 144, 119742. https://doi.org/10.1016/j.est.2025.119742
