# OntoGrader

MVP de correção automática de modelos conceituais **ER (ERDPlus)** e **OntoUML (Visual Paradigm)**.

O OntoGrader compara a submissão do estudante com um gabarito (*golden reference*) e oferece duas abordagens de avaliação: estrutural (determinística) e semântica (relatório via OpenAI).

## Funcionalidades

- Avaliação estrutural quantitativa (Abordagem 1)
- Relatório semântico em Markdown gerado por IA (Abordagem 2)
- Minimundos extensíveis por pasta (`miniworlds/miniworld_XX/`)
- Interface desktop em Flet (tema escuro, maximizada e responsiva)
- Exportação do relatório da IA em `.md`

## Requisitos

- Python 3.11+
- Conta OpenAI com chave de API e créditos (necessária apenas para a Abordagem 2)

## Instalação

```bash
git clone https://github.com/Gamalho76/ontograder.git
cd ontograder
python -m venv .venv
```

**Windows**

```bash
.venv\Scripts\activate
pip install -r requirements.txt
```

**Linux / macOS**

```bash
source .venv/bin/activate
pip install -r requirements.txt
```

## Configuração

1. Copie `.env.example` para `.env`
2. Preencha a chave:

```env
OPENAI_API_KEY=sk-sua-chave-aqui
```

3. Opcional:

```env
OPENAI_MODEL=gpt-4.1
OPENAI_TIMEOUT=180
```

> O arquivo `.env` **não** é versionado. Nunca envie a chave da OpenAI para o Git.

## Execução

```bash
python main.py
```

A janela abre maximizada. Use **F11** para tela cheia e **Esc** para sair dela.

### Fluxo de uso

1. Escolha o minimundo
2. Selecione o tipo de modelo (ER ou OntoUML)
3. Envie o arquivo JSON do estudante (exportação ERDPlus ou Visual Paradigm)
4. Clique em **Avaliar Modelo** (estrutural) e/ou **Gerar Relatório com IA**

## Minimundos incluídos

| ID | Tema | Gabaritos |
|---|---|---|
| `miniworld_01` | Sistema Acadêmico | ER + OntoUML |
| `miniworld_02` | Sistema de Restaurante | ER + OntoUML |
| `miniworld_03` | Sistema de Hospedagem | ER + OntoUML |

Amostras de aluno para teste estão em `miniworlds/miniworld_XX/student_samples/` (quando disponíveis).

## Estrutura do projeto

```text
ontograder/
├── main.py                 # Interface Flet
├── config.py               # Configuração e descoberta de minimundos
├── domain/                 # Parsers e avaliadores (estrutural + LLM)
├── ager/                   # Modelo/pontuação ER (ERDPlus)
├── agontoumlvp/            # Modelo/pontuação OntoUML (Visual Paradigm)
├── miniworlds/             # Gabaritos, rubricas e amostras
├── llm_templates/          # System prompt e modelos de relatório
├── assets/                 # Logo e ícone
├── ui/                     # Componentes e views da interface
├── .env.example            # Modelo de configuração (sem segredos)
└── requirements.txt
```

## Adicionando um novo minimundo

1. Crie a pasta `miniworlds/miniworld_04/`
2. Inclua `description.txt`
3. Inclua pelo menos um gabarito:
   - `golden_er.json`
   - `golden_ontouml.json`
4. (Opcional) `rubric.json` com os pesos da avaliação estrutural
5. Reinicie o app — a descoberta é automática

## Stack

- [Flet](https://flet.dev/) — interface desktop
- [OpenAI API](https://platform.openai.com/) — relatório semântico
- Python 3.11+

## Licença

Este projeto está sob a licença [MIT](LICENSE).

## Créditos

Projeto acadêmico — UVV (Universidade Vila Velha).
