# Trabalho futuro — quantificação das dependências causais com Noisy-OR

> **Status:** análise **exploratória**, fora do escopo principal do artigo. No artigo, o DEMATEL é usado apenas para caracterizar a estrutura causal (Etapa 5 de [discussao.md](discussao.md)), e a Rede Bayesiana é mantida com eventos independentes. Este documento guarda a formulação desenvolvida para quantificar essas dependências sobre o **DAG da Etapa 5**, como base para um trabalho seguinte.
>
> - Código: [`etapas/exploratorio/modelo_dependente_noisyor.py`](../etapas/exploratorio/modelo_dependente_noisyor.py) e [`src/hebn/dependente.py`](../src/hebn/dependente.py)
> - Saídas: [`resultados/exploratorio/`](../resultados/exploratorio) (não entram em `resultados.xlsx` nem na síntese)
> - Os resultados de mitigação e de sensibilidade a κ (últimas seções) são da versão anterior do pipeline (commit `008def8`), quando o modelo dependente fazia parte da análise principal. Para reproduzi-los: `git checkout 008def8`.

**Ponto de partida.** O DAG da Etapa 5 tem 6 arcos entre 6 core factors: X9→X2, X2→X35, X2→X28, X29→X28, X28→X31 e X35→X31. Para que ele entre nas probabilidades da Rede Bayesiana, cada filho (X2, X35, X28, X31) precisa de uma tabela de probabilidade condicional. A formulação abaixo gera essas tabelas a partir das influências do DEMATEL.

## 1. Noisy-OR: o que é, como funciona e para que serve

### O problema que o Noisy-OR resolve

Numa Rede Bayesiana, cada nó precisa de uma **tabela de probabilidade condicional (CPT)**, que dá P(nó = falha) para **cada combinação** de estados dos pais. Com k pais binários são 2ᵏ combinações: 4 linhas para 2 pais, 128 para 7, 2048 para 11 (como E10). Preencher essas tabelas exige dados ou opinião de especialistas que normalmente não existem. Além disso, o DEMATEL fornece **intensidades de influência** (números entre 0 e 1), e não probabilidades condicionais.

### O que é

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

### Exemplo: a CPT de X28 no modelo

X28 (concentração de tensões por corrosão) tem dois pais causais: X29 (defeitos de fabricação), com q = 0,291, e X2 (excesso de H₂), com q = 0,338. O *leak* calibrado é ℓ = 0,027.

| X29 | X2 | P(X28 = falha \| pais) | Cálculo |
|---|---|---|---|
| ok | ok | **0,027** | só a causa própria: ℓ |
| ok | falha | 0,356 | 1 − (1 − 0,027)(1 − 0,338) |
| falha | ok | 0,310 | 1 − (1 − 0,027)(1 − 0,291) |
| falha | falha | **0,543** | 1 − (1 − 0,027)(1 − 0,291)(1 − 0,338) |

Sem nenhum pai em falha, a chance de X28 falhar em 40 anos é de 2,7%. Se X2 falhar, ela sobe para 35,6%; se X2 e X29 falharem, para 54,3%.

### Para que o Noisy-OR foi usado neste trabalho

A mesma função (`cpt_noisy_or` em [`src/hebn/rede.py`](../src/hebn/rede.py)) é usada em três lugares:

| Uso | Parâmetros | Objetivo |
|---|---|---|
| Portas da árvore de falhas (E1…E11, FAULT) | q = 1, ℓ = 0 | Reproduzir exatamente a lógica OR do artigo (Etapa 2 da análise principal) |
| **Arcos causais entre core factors** | q_ij = κ · t̂_ij, ℓ calibrado | **Transformar as influências do DEMATEL em probabilidades condicionais** (este documento) |
| Porta FAULT na análise de robustez | q = 0,6 a 0,9 | Testar a hipótese de que todo modo de falha leva à ruptura (Etapa 7 da análise principal) |

No segundo uso, que é o central, a probabilidade de causação é **q_ij = κ · t̂_ij**:
- **t̂_ij** é o elemento da matriz total T do DEMATEL (influência de i sobre j) dividido pelo maior elemento fora da diagonal. Fica entre 0 e 1, e a influência mais forte vale 1. É a **força relativa** de cada arco, dada pelos especialistas. Valores usados: X9→X2 = 0,77; X2→X35 = 0,98; X2→X28 = 0,96; X29→X28 = 0,83; X28→X31 = 0,98; X35→X31 = 0,88.
- **κ** é um fator de escala único que converte "força relativa" em "probabilidade de causação". O DEMATEL não fornece essa escala, por isso κ é tratado por sensibilidade (última seção).

O Noisy-OR foi escolhido por quatro motivos:
1. É **coerente com a árvore**, que já é toda OR. A porta OR é um caso particular dele.
2. Precisa de **poucos parâmetros**: um por arco (que vem do DEMATEL) e um *leak* por nó.
3. É **monótono**: mais pais em falha nunca diminuem a probabilidade do filho, o que é fisicamente esperado.
4. Os parâmetros têm **interpretação direta** ("probabilidade de X2 causar X28").

### O que é a calibração do *leak*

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
- para avaliar o modelo em outros tempos t, o *leak* é convertido numa taxa intrínseca λ°ᵢ = −ln(1 − ℓᵢ)/40 (como na Etapa 3 da análise principal). As marginais coincidem com FP exatamente em t = 40.

Com κ = 0,35, a parcela **intrínseca** da probabilidade de cada filho é:

| X2 | X35 | X28 | X31 |
|---|---|---|---|
| 78% | 65% | 51% | 45% |

Quanto mais a jusante na cadeia causal, maior a parte da probabilidade que vem das causas a montante. X31, o último elo, recebe mais da metade de sua probabilidade de X28 e X35. Essa decomposição explica os resultados da mitigação (seção “Mitigação no modelo dependente”).

### O artigo base faz isso?

**Não.** O Noisy-OR, a calibração do *leak* e a própria Rede Bayesiana são o **passo seguinte** desta linha de pesquisa (o artigo atual fica na BN independente). No artigo:

- a FFTA calcula a probabilidade do evento topo **assumindo independência** entre os eventos básicos. Os autores reconhecem essa simplificação na Seção 3.1.1 e citam o forte acoplamento entre os fatores como motivação para usar o DEMATEL;
- o DEMATEL é usado **em separado**, para ordenar os fatores (centralidade e causalidade) e descrever as cadeias causais de forma **qualitativa** (Tabelas 9 e 10 e Fig. 7). As influências do DEMATEL **não alteram nenhuma probabilidade** da árvore;
- não há tabelas de probabilidade condicional, inferência diagnóstica nem dimensão temporal. Nas limitações, os próprios autores apontam que as correlações dependentes do tempo entre os fatores não foram consideradas.

Ou seja, o artigo **identifica** as dependências, mas não as **quantifica** em termos de probabilidade. A formulação proposta aqui fecharia essa lacuna: o Noisy-OR transforma a matriz do DEMATEL em probabilidades condicionais, e a calibração garante que a comparação com o modelo independente do artigo seja justa. É o que permite calcular, por exemplo, que a falha de X2 multiplica por 6,9 a probabilidade de X28 (Seção 3), ou que mitigar X31 rende metade do que o modelo independente sugere (seção “Mitigação no modelo dependente”).

O uso do Noisy-OR para converter árvores de falhas em Redes Bayesianas e para representar relações causais incertas é consolidado na literatura de confiabilidade (Bobbio et al., 2001; Khakzad et al., 2011). A novidade aqui está em **parametrizá-lo com o DEMATEL** e em **calibrar o leak para preservar as marginais**.

## 2. Confiabilidade: independente × dependente

| | Independente | Dependente |
|---|---|---|
| R(40) | 0,542 | 0,591 |
| MTTF (anos) | 65,3 | 76,1 |
| B10 (anos) | 6,9 | 8,0 |

![R(t) independente × dependente](../resultados/exploratorio/figuras/04_R_t_independente_vs_dependente.png)

**Discussão.** À primeira vista é contraintuitivo que o modelo com dependências dê uma confiabilidade **maior**. Como as marginais foram mantidas iguais, a correlação positiva faz as falhas acontecerem **juntas, nos mesmos cenários**. Numa porta OR, basta uma falha para derrubar o sistema, e falhas concentradas em menos cenários reduzem P(união). Portanto, ignorar a dependência é **conservador** para o evento topo. O efeito relevante da dependência está na inferência condicional e na mitigação, mostradas a seguir.

## 3. Propagação condicional

![Propagação condicional](../resultados/exploratorio/figuras/04_propagacao_condicional.png)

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


## 4. Mitigação no modelo dependente

No modelo dependente, o fator de mitigação multiplica só a **taxa intrínseca** λ°ᵢ (o *leak*) dos nós filhos, e a redução se propaga aos descendentes pelos arcos Noisy-OR. Os fatores são os mesmos da Etapa 6 da análise principal.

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

**Discussão — a priorização muda quando se consideram as dependências.**

1. **Causas-raiz ganham importância.** X9 (H₂S) e X29 (defeitos de soldagem) não têm pais causais. Mitigá-los reduz também a probabilidade dos descendentes (X2, X28, X35, X31). Por isso, rendem **mais** no modelo dependente. O controle de H₂S passa a ser a melhor medida individual. O caso de X4 é diferente: ele está fora do subgrafo causal, e seu ganho relativo maior no modelo dependente vem só do MTTF de base mais alto. A mesma redução de taxa rende mais anos quando a taxa total do sistema é menor.
2. **Mitigar efeitos rende menos do que parece.** No modelo independente, o alívio de tensões pós-solda (X31) é de longe a melhor medida individual (+8,7%). No dependente, cai para +4,3%. Mais da metade da probabilidade de X31 vem de X28 e X35, e o tratamento térmico só atua na parcela intrínseca. O mesmo vale para X28 e X35.
3. **A melhor cadeia muda.** No modelo independente, a cadeia C4 (fadiga dinâmica) é a melhor (+21,1%). No dependente, é a C3 (ambiente–material: X9 → X2 → X28, +14,4%), justamente a cadeia que começa numa causa-raiz.
4. **O pacote abrangente rende menos no modelo dependente** (+42% contra +54%). O modelo independente **superestima** o benefício das medidas aplicadas a nós de efeito, porque conta duas vezes a redução de risco que, na realidade, vem das causas a montante.

**Implicação prática.** Os recursos de prevenção devem ir primeiro para as **fontes** do acoplamento: a qualidade do gás (H₂S, X9), o controle da concentração de H₂ (X2) e a qualidade da soldagem (X29). Medidas sobre os sintomas mecânicos (X28, X31, X35) vêm depois. Isso concorda com a leitura causal do DEMATEL e acrescenta a ela uma **quantificação** em anos de vida.


## 5. Força das dependências (κ)

| κ/κ_max | R(40) | MTTF | P(X28 \| X2 = falha) | P(X31 \| X28 = falha) | ΔMTTF mitigando X2 |
|---|---|---|---|---|---|
| 0,25 | 0,566 | 70,3 | 0,207 | 0,215 | 4,84% |
| 0,50 | 0,591 | 76,1 | 0,363 | 0,390 | 4,56% |
| 0,75 | 0,617 | 82,7 | 0,522 | 0,583 | 4,21% |
| 1,00 | 0,641 | 89,8 | 0,684 | 0,776 | 3,76% |
| *independente* | 0,542 | 65,3 | 0,053 | 0,056 | 5,08% |

Todas as tendências são **monótonas** em κ. Quanto mais forte o acoplamento, maior a confiabilidade do sistema (efeito de concentração da Seção 2), mais forte a propagação condicional e menor o ganho de mitigar só a parcela intrínseca de X2. As conclusões qualitativas não dependem do valor exato de κ, que os dados do artigo não permitem identificar.

