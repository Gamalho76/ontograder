# RELATÓRIO DE AVALIAÇÃO DIAGRAMÁTICA (AUTOGRADER)

## 1. Resumo da Avaliação

- **Nota Final:** <nota_0_a_10_com_uma_casa_decimal> / 10.0
- **Percentual de Coincidência Estrutural:** <percentual>%
- **Tipo de Modelo:** OntoUML

## 2. Visão Geral da Comparação

| Categoria | Esperado (Gabarito) | Identificado no Teste | Status |
|---|---|---|---|
| Entidades / Classes | <quantidade no gabarito> | <quantidade no aluno> | <OK ou Divergente> |
| Atributos | <quantidade no gabarito> | <quantidade no aluno> | <OK ou Divergente> |
| Relacionamentos / Associações | <quantidade no gabarito> | <quantidade no aluno> | <OK ou Divergente> |
| Estereótipos Ontológicos | <quantidade no gabarito> | <quantidade no aluno> | <OK ou Divergente> |

## 3. Análise Detalhada de Diferenças

### 3.1. Entidades / Classes e Estereótipos

- **Elementos Corretos:**
  - <Classe> - Estereótipo: <kind, subkind, phase, role, relator, mode, quality, category, mixin, datatype...>
- **Elementos Faltantes (Gabarito → Aluno):**
  - <Classe faltante> - Esperava-se a presença desta classe com o estereótipo <estereótipo>, <explicando o papel dela no modelo>. Se não houver, escreva "Nenhum elemento faltante."
- **Elementos Incorretos ou Sobrantes:**
  - <Classe extra, ou com estereótipo diferente do gabarito (informe esperado vs. encontrado)>. Se não houver, escreva "Nenhum elemento sobrou ou foi nomeado incorretamente."

### 3.2. Atributos e Tipagem

- **Divergências de Atributos:**
  - <Classe>: <atributos faltantes, extras ou com tipo divergente, e a causa quando for consequência de outra falha>

### 3.3. Relacionamentos, Cardinalidades e Restrições

- **Associações Incorretas ou Faltantes:**
  - Entre <Classe A> e <Classe B> (<mediation, material, characterization, generalization, componentOf...>): <relação esperada, com cardinalidades do gabarito>. <O que o aluno modelou no lugar, com as cardinalidades encontradas.>

## 4. Diagnóstico Ontológico e Semântico

*(Análise de consistência lógica dos conceitos de ontologia e UFO)*

- **<Tema do erro, ex.: Modelagem de Relatores e Reificação, Rigidez e Identidade, Papéis vs. Tipos Rígidos>:**
  - <explicação do erro à luz da UFO/OntoUML e da violação ontológica cometida, citando os elementos envolvidos>

## 5. Recomendações e Próximos Passos

1. **<Título da correção 1>:** <correção concreta e objetiva>
2. **<Título da correção 2>:** <correção concreta e objetiva>
3. **<Título da correção 3>:** <correção concreta e objetiva>
