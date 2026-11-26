# Análise bayesiana de fragilização por hidrogênio em tanques de armazenamento

**Rede Bayesiana para fragilização por hidrogênio (HE) em tanques de H₂**
Base: Zhang et al. (2026), *Journal of Energy Storage* 144, 119742 (FFTA–DEMATEL).
Configuração: cenário B (FP recalculados), T = 40 anos, taxas de falha constantes (exponencial), κ = 0,5·κ_max.

> Todos os números abaixo vêm de `python etapas/executar_tudo.py`. As tabelas completas estão em
> [`resultados/tabelas/`](../resultados/tabelas) e na planilha [`resultados/resultados.xlsx`](../resultados/resultados.xlsx);
> as saídas de texto de cada etapa estão em [`resultados/logs/`](../resultados/logs).

---

## Etapa 0 — Dados de entrada: consistência da Tabela 4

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

O artigo normaliza a matriz de influência direta com s = 3,0, mas a maior soma de linha (e de coluna) é 3,42. Com s < máx. soma, a matriz normalizada tem linhas com soma > 1, e a série da matriz total (X + X² + …) não tem garantia de convergência. O sintoma aparece na Tabela 9, em que ΣR ≠ ΣC. Com a normalização padrão (s = 3,42), obtém-se ΣR = ΣC = 51,83.

| Fator | R+C recalc. | R−C recalc. | R+C artigo | R−C artigo |
|---|---|---|---|---|
| X28 | 16,45 | −0,08 | 4,32 | **+1,72** |
| X31 | 15,38 | −0,20 | 3,44 | −0,08 |
| X35 | 15,21 | −0,11 | 3,89 | +0,01 |
| X2 | 15,05 | **+1,36** | 4,03 | +0,93 |
| X9 | 14,94 | −0,70 | 3,92 | −0,28 |
| X4 | 13,51 | −0,28 | 3,58 | −0,14 |
| X29 | 13,13 | +0,01 | 2,98 | −0,18 |

**Discussão.** A escala de R+C muda, mas **X28 continua sendo o fator mais central**, o que confirma a conclusão do artigo. O que muda é o papel causal. No recálculo, **X2 (concentração excessiva de H₂) é a principal causa** (R−C = +1,36), e X28 passa a ser levemente um efeito (−0,08). No artigo, X28 era a causa dominante (+1,72). Fisicamente, o recálculo também é coerente: o excesso de hidrogênio no vaso é o agente primário da fragilização e favorece a concentração de tensões em defeitos de corrosão.

### 4.2 Arcos acíclicos

Uma BN precisa ser um grafo **acíclico**, mas as cadeias da Tabela 10 contêm dois ciclos (X28 ↔ X2 e X28 ↔ X31). Em cada par, foi mantido o arco que sai do fator de maior R−C. Com os valores recalculados, saem X28→X2 e X31→X28. **Com os valores do artigo, sairia X2→X28**: o recálculo inverte o sentido desse par. Arcos mantidos: X9→X2, X2→X35, X2→X28, X29→X28, X28→X31, X35→X31.

![BN dependente](../resultados/figuras/04_estrutura_BN_dependente.png)

### 4.3 Calibração

As CPTs dos nós filhos são Noisy-OR com q = κ·t̂ e um *leak* calibrado para que **a marginal de cada evento continue igual ao seu FP**. Assim, a diferença entre os modelos vem só da dependência. O maior κ viável é 0,70 (cenário B) e 0,49 (cenário A). Com κ = 0,35, a parcela **intrínseca** (que não vem dos pais) da probabilidade de cada filho é:

| X2 | X35 | X28 | X31 |
|---|---|---|---|
| 78% | 65% | 51% | 45% |

Quanto mais a jusante na cadeia causal, maior a parte da probabilidade que vem das causas a montante. X31, o último elo, recebe mais da metade de sua probabilidade de X28 e X35.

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
4. O DEMATEL recalculado mantém X28 como fator mais central, mas aponta **X2 como principal causa**, invertendo o arco X28 ↔ X2.
5. Com as dependências, a falha de uma causa aumenta de 2,5 a 8 vezes a probabilidade dos seus efeitos. Para o evento topo, ignorar a dependência é conservador.
6. **A priorização da mitigação muda**: as causas-raiz (X9, X29, X2) ganham peso, as medidas sobre efeitos (X31, X28, X35) perdem, e o modelo independente superestima o ganho do pacote abrangente (54% contra 42%).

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
