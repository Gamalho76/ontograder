# ARCHITECTURE & IMPLEMENTATION PLAN: AutoGrader ERD/OntoUML MVP

## 1. Visão Geral do Projeto
Desenvolvimento de uma aplicação desktop/web GUI local **sem persistência de dados** (em memória), utilizando **Python 3.11+** e **Flet**. O sistema atuará como um corretor automático (AutoGrader) para modelagens conceituais cobrindo dois domínios:
1. **Modelagem Relacional / ER:** arquivos JSON exportados do **ERDPlus**.
2. **Modelagem Ontológica / OntoUML:** arquivos JSON exportados do **Visual Paradigm** (usando o plugin/schema OntoUML).

O sistema avaliará submissões de estudantes comparando-as com **Golden References** (modelos de referência) em **3 minimundos iniciais**, com arquitetura preparada para fácil expansão por estudantes de Iniciação Científica (IC).

---

## 2. Abordagens de Avaliação

### Abordagem 1: Verificação Estrutural Quantitativa (Parser Determinístico)
* **Objetivo:** Comparação estritamente quantitativa e estrutural.
* **Mecanismo:**
  1. Leitura dos JSONs via parsers dedicados (`ERDPlusParser` e `OntoUMLParser`).
  2. Mapeamento das estruturas internas (AST do modelo).
  3. Comparação de elementos:
     * **ER:** Quantidade de Entidades, Atributos (Simples, Multivalorados, Derivados, Chave) e Relacionamentos (1:1, 1:N, N:M).
     * **OntoUML:** Quantidade de Classes, Estereótipos (`«kind»`, `«subkind»`, `«phase»`, `«role»`, `«relator»`, `«mode»`, etc.), Relações (`mediation`, `material`, `characterization`) e Generalization Sets.
  4. Cálculo de nota percentual ($0 - 100\%$) com base nos pesos configurados por minimundo.

### Abordagem 2: Análise Semântica e Expressividade via LLM
* **Objetivo:** Análise qualitativa profunda e emissão de relatório detalhado.
* **Mecanismo:**
  1. Consolidação da diferença estrutural (saída da Abordagem 1) + contexto do minimundo + JSONs brutos.
  2. Envio do prompt estruturado para a LLM (OpenAI API / LiteLLM).
  3. Geração de um relatório seguindo estritamente o template Markdown predefinido (`report_template.md`).

---

## 3. Estrutura de Diretórios do Projeto

```text
autograder/
├── main.py                       # Ponto de entrada do Flet
├── config.py                     # Registrador de Minimundos e Configurações Globais
├── domain/
│   ├── models/                   # Dataclasses (Entity, Attribute, Relationship, Stereotype, Class)
│   │   ├── base.py
│   │   ├── er_models.py
│   │   └── ontouml_models.py
│   ├── parsers/                  # Parsers de JSON
│   │   ├── base_parser.py        # Classe Abstrata para Parsers
│   │   ├── erdplus_parser.py     # Parser para ERDPlus JSON
│   │   └── ontouml_parser.py     # Parser para Visual Paradigm OntoUML JSON
│   └── evaluators/               # Motores de Avaliação
│       ├── structural_evaluator.py # Calculador de pontuação quantitativa
│       └── llm_evaluator.py        # Integrador com LLM e formatador de relatório
├── miniworlds/                   # Repositório Extensível para Iniciação Científica
│   ├── base_miniworld.py         # Schema padrão para novos minimundos
│   ├── miniworld_01/             # Minimundo 1
│   │   ├── description.txt
│   │   ├── golden_er.json
│   │   ├── golden_ontouml.json
│   │   └── rubric.json
│   ├── miniworld_02/             # Minimundo 2
│   └── miniworld_03/             # Minimundo 3
├── llm_templates/
│   └── report_template.md        # Modelo obrigatório do relatório em Markdown
└── ui/
    ├── components/               # Componentes Flet (Upload, Cards de Resultado, Tabela)
    └── views/                    # Visualizações (Abordagem 1: Estrutural, Abordagem 2: Relatório)
```

---

## 4. Arquitetura de Extensibilidade para Iniciação Científica (IC)

Para permitir que alunos de IC adicionem novos minimundos sem alterar o código principal do sistema:

1. Cada novo minimundo será uma pasta em `miniworlds/miniworld_XX/`.
2. O arquivo `config.py` fará a varredura automática (`auto-discovery`) dessas pastas ao iniciar a aplicação.
3. O contrato de minimundo é definido pela classe abstrata:
```python
# miniworlds/base_miniworld.py
from dataclasses import dataclass
from typing import Dict

@dataclass
class MiniworldConfig:
    id: str
    name: str
    description_path: str
    golden_er_path: str
    golden_ontouml_path: str
    rubric_weights: Dict[str, float]
```

---

## 5. Checklist de Implementação (Roadmap para Cursor AI)

### Fase 1: Domain Models e Parsers
- [ ] Criar dataclasses em `domain/models/` para representar os elementos de ER e OntoUML.
- [ ] Implementar `domain/parsers/base_parser.py` (interface base).
- [ ] Implementar `domain/parsers/erdplus_parser.py` para extrair entidades, atributos e relacionamentos.
- [ ] Implementar `domain/parsers/ontouml_parser.py` para extrair classes, estereótipos e relações do JSON do Visual Paradigm.

### Fase 2: Motor de Avaliação Estrutural (Abordagem 1)
- [ ] Implementar `domain/evaluators/structural_evaluator.py`.
- [ ] Criar funções de correspondência (matching) quantitativa entre o JSON do estudante e a Golden Reference.
- [ ] Aplicar fórmula de ponderação parametrizada via `rubric.json`.

### Fase 3: Motor de Avaliação via LLM (Abordagem 2)
- [ ] Criar o template `llm_templates/report_template.md` com as seções:
  - *Resumo Executivo*
  - *Divergências Estruturais*
  - *Análise Semântica e Equívocos Ontológicos*
  - *Recomendações e Correções Sugeridas*
- [ ] Implementar `domain/evaluators/llm_evaluator.py` configurado para chamar a API e injetar o resultado no template.

### Fase 4: Interface Gráfica (Flet)
- [ ] Construir layout base em `main.py` com navegação lateral (Sidebar) e área de conteúdo.
- [ ] Desenvolver seletor de Minimundo e seletor de Tipo de Modelo (ER vs OntoUML).
- [ ] Implementar componente de seleção/upload dos arquivos JSON do estudante.
- [ ] Criar a visão da **Abordagem 1**: exibições de notas, percentuais e tabela de comparação detalhada.
- [ ] Criar a visão da **Abordagem 2**: renderizador de Markdown com botão para download/copiar relatório.

### Fase 5: População dos Minimundos Iniciais e Validação
- [ ] Criar os arquivos de teste para `miniworld_01`, `miniworld_02` e `miniworld_03`.
- [ ] Validar resiliência dos parsers contra JSONs malformados ou incompletos.