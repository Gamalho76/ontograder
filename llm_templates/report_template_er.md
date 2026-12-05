# RELATÓRIO DE AVALIAÇÃO DIAGRAMÁTICA (AUTOGRADER)

## 1. Resumo da Avaliação

- **Nota Final:** <nota_0_a_10_com_uma_casa_decimal> / 10.0
- **Percentual de Coincidência Estrutural:** <percentual>%
- **Tipo de Modelo:** Modelo ER (ERDPlus / React Flow Schema)

## 2. Visão Geral da Comparação

| Categoria | Esperado (Gabarito) | Identificado no Teste | Status |
|---|---|---|---|
| Entidades / Classes | <quantidade> (<nomes das entidades do gabarito>) | <quantidade> (<nomes das entidades do aluno>) | <OK ou Divergente> |
| Atributos | <quantidade no gabarito> | <quantidade no aluno> | <OK ou Divergente> |
| Relacionamentos / Associações | <quantidade> (<nomes dos relacionamentos do gabarito>) | <quantidade> (<nomes dos relacionamentos do aluno>) | <OK ou Divergente> |
| Estereótipos Ontológicos (apenas OntoUML) | N/A | N/A | N/A |

## 3. Análise Detalhada de Diferenças

### 3.1. Entidades / Classes e Estereótipos

- **Elementos Corretos:**
  - <entidade> - Tipo: <Entidade Regular ou Entidade Fraca>
- **Elementos Faltantes (Gabarito → Aluno):**
  - <entidade faltante, ou "Nenhuma entidade faltante.">
- **Elementos Incorretos ou Sobrantes:**
  - <entidade extra ou incorreta, ou "Nenhum elemento extra de entidade identificado.">

### 3.2. Atributos e Tipagem

- **Divergências de Atributos:**
  - <Entidade>: <atributos faltantes, extras ou com tipagem divergente (chave/PK, simples, composto, multivalorado, derivado)>

### 3.3. Relacionamentos, Cardinalidades e Restrições

- **Associações Incorretas ou Faltantes:**
  - Entre <Entidade A> e <Entidade B>:
    - Relacionamento esperado: <nome> (cardinalidade <Entidade A> (min,max) vs <Entidade B> (min,max))
    - Encontrado: <o que o aluno modelou, ou "Faltante / Ausente na submissão do aluno.">

## 4. Diagnóstico Ontológico e Semântico

- **Erros de Rigidez / Identidade (OntoUML):**
  - N/A (modelo submetido em notação Entidade-Relacionamento).
- **Erros de Modelagem ER:**
  - <omissões, divergências de cardinalidade ou de identificação, explicando a regra de negócio violada>

## 5. Recomendações e Próximos Passos

1. **Ação de Correção 1:** <correção concreta e objetiva>
2. **Ação de Correção 2:** <correção concreta e objetiva>
3. **Ação de Correção 3:** <correção concreta e objetiva>
