"""Abordagem 2: relatório semântico gerado por LLM (API da OpenAI).

Fluxo:
1. Lê o *system prompt* e o modelo de relatório (ER ou OntoUML) de ``llm_templates/``.
2. Monta a mensagem com o modelo de relatório + ``golden_reference.json`` + ``student_model.json``.
3. Chama a API da OpenAI (Chat Completions) e devolve o relatório em Markdown.

Configuração (arquivo ``.env`` na raiz do projeto, veja ``.env.example``):
    OPENAI_API_KEY   chave da API (obrigatória)
    OPENAI_MODEL     modelo a usar (padrão: ``gpt-4.1``)
    OPENAI_TIMEOUT   timeout em segundos (padrão: 180)
"""

from __future__ import annotations

import json
import os
import re
import ssl
from dataclasses import dataclass
from pathlib import Path
from typing import Any

import httpx
import openai
from dotenv import load_dotenv
from openai import OpenAI

from domain.parsers.json_loader import ModelFileError, load_json_bytes, load_json_file
from miniworlds.base_miniworld import MODEL_ER, MODEL_ONTOUML

PROJECT_ROOT = Path(__file__).resolve().parents[2]
ENV_FILE = PROJECT_ROOT / ".env"
TEMPLATES_DIR = PROJECT_ROOT / "llm_templates"

SYSTEM_PROMPT_FILE = "system_prompt.md"
REPORT_TEMPLATE_FILES = {
    MODEL_ER: "report_template_er.md",
    MODEL_ONTOUML: "report_template_ontouml.md",
}
MODEL_LABELS = {
    MODEL_ER: "ER (ERDPlus)",
    MODEL_ONTOUML: "OntoUML (Visual Paradigm)",
}

DEFAULT_MODEL = "gpt-4.1"
DEFAULT_TIMEOUT_SECONDS = 180.0
DEFAULT_TEMPERATURE = 0.2  # só enviada a modelos que aceitam (família gpt-4*)

_SCORE_PATTERN = re.compile(
    r"Nota\s+Final[^0-9\n]{0,10}([0-9]+(?:[.,][0-9]+)?)\s*/\s*10", re.IGNORECASE
)
_FENCE_PATTERN = re.compile(r"^```(?:markdown|md)?\s*\n(.*)\n```\s*$", re.DOTALL | re.IGNORECASE)


class LLMEvaluationError(Exception):
    """Falha ao gerar o relatório (mensagem já pronta para exibir ao usuário)."""


class LLMConfigurationError(LLMEvaluationError):
    """Configuração ausente ou inválida (ex.: chave da OpenAI não definida)."""


@dataclass(frozen=True)
class LLMSettings:
    api_key: str
    model: str = DEFAULT_MODEL
    timeout_seconds: float = DEFAULT_TIMEOUT_SECONDS

    @classmethod
    def from_env(cls) -> LLMSettings:
        """Lê ``.env`` (se existir) e as variáveis de ambiente.

        O ``.env`` é relido a cada chamada e tem prioridade sobre variáveis já
        definidas no sistema, então trocar a chave não exige reiniciar o app.
        """
        load_dotenv(ENV_FILE, override=True)
        api_key = os.getenv("OPENAI_API_KEY", "").strip()
        if not api_key:
            raise LLMConfigurationError(
                "Chave da OpenAI não configurada. Crie o arquivo '.env' na raiz do projeto "
                "com a linha OPENAI_API_KEY=sua-chave (veja '.env.example')."
            )
        try:
            timeout = float(os.getenv("OPENAI_TIMEOUT", "") or DEFAULT_TIMEOUT_SECONDS)
        except ValueError:
            timeout = DEFAULT_TIMEOUT_SECONDS
        return cls(
            api_key=api_key,
            model=os.getenv("OPENAI_MODEL", "").strip() or DEFAULT_MODEL,
            timeout_seconds=timeout,
        )


@dataclass(frozen=True)
class LLMReport:
    markdown: str
    score: float | None  # nota 0-10 extraída de "Nota Final", se encontrada
    model: str


# ---------------------------------------------------------------- templates / prompt
def _read_template(name: str) -> str:
    path = TEMPLATES_DIR / name
    try:
        return path.read_text(encoding="utf-8-sig").strip()
    except OSError as exc:
        raise LLMConfigurationError(f"Arquivo de template não encontrado: {path}") from exc


def load_system_prompt() -> str:
    return _read_template(SYSTEM_PROMPT_FILE)


def load_report_template(model_type: str) -> str:
    try:
        file_name = REPORT_TEMPLATE_FILES[model_type]
    except KeyError as exc:
        raise LLMEvaluationError(f"Tipo de modelo desconhecido: {model_type!r}.") from exc
    return _read_template(file_name)


def _compact_json(data: Any) -> str:
    """JSON minificado (sem espaços) para economizar tokens, sem alterar o conteúdo."""
    return json.dumps(data, ensure_ascii=False, separators=(",", ":"))


def build_messages(
    model_type: str,
    golden: Any,
    student: Any,
    *,
    miniworld_name: str | None = None,
) -> list[dict[str, str]]:
    """Monta as mensagens enviadas ao LLM (system prompt + modelo de relatório + 2 JSONs)."""
    report_template = load_report_template(model_type)
    context = [f"Tipo de modelo: {MODEL_LABELS.get(model_type, model_type)}"]
    if miniworld_name:
        context.append(f"Minimundo: {miniworld_name}")

    user_content = "\n".join(
        [
            *context,
            "",
            "Compare o modelo do aluno (student_model.json) com o modelo de referência "
            "(golden_reference.json) e responda com o relatório em Markdown, seguindo "
            "EXATAMENTE a estrutura do modelo de relatório abaixo.",
            "",
            "<report_template>",
            report_template,
            "</report_template>",
            "",
            "<golden_reference.json>",
            _compact_json(golden),
            "</golden_reference.json>",
            "",
            "<student_model.json>",
            _compact_json(student),
            "</student_model.json>",
        ]
    )
    return [
        {"role": "system", "content": load_system_prompt()},
        {"role": "user", "content": user_content},
    ]


# ---------------------------------------------------------------- chamada à API
def _build_client(settings: LLMSettings) -> OpenAI:
    # ``ssl.create_default_context()`` usa o repositório de certificados do sistema
    # (no Windows, inclui a CA de antivírus/proxy corporativo), o que evita o erro
    # CERTIFICATE_VERIFY_FAILED que o certifi embutido do httpx causa nesses ambientes.
    http_client = httpx.Client(
        verify=ssl.create_default_context(),
        timeout=httpx.Timeout(settings.timeout_seconds, connect=20.0),
    )
    return OpenAI(api_key=settings.api_key, http_client=http_client)


def _supports_temperature(model: str) -> bool:
    return model.lower().startswith("gpt-4")


def _clean_report(text: str) -> str:
    text = text.strip()
    match = _FENCE_PATTERN.match(text)
    return match.group(1).strip() if match else text


def extract_score(report_md: str) -> float | None:
    """Extrai a nota (0-10) da linha "Nota Final: X / 10.0" do relatório."""
    match = _SCORE_PATTERN.search(report_md)
    if not match:
        return None
    value = float(match.group(1).replace(",", "."))
    return value if 0 <= value <= 10 else None


def _describe_api_error(exc: Exception, model: str) -> str:
    if isinstance(exc, openai.AuthenticationError):
        return "A OpenAI recusou a chave (inválida, revogada ou sem permissão). Confira OPENAI_API_KEY no '.env'."
    if isinstance(exc, openai.RateLimitError):
        return (
            "Limite de requisições ou cota da OpenAI atingido. Verifique créditos/billing "
            "da sua conta em platform.openai.com e tente novamente em instantes."
        )
    if isinstance(exc, (openai.NotFoundError, openai.PermissionDeniedError)):
        return f"O modelo '{model}' não está disponível para a sua conta. Ajuste OPENAI_MODEL no '.env'."
    if isinstance(exc, openai.APITimeoutError):
        return "A OpenAI demorou demais para responder. Tente novamente ou aumente OPENAI_TIMEOUT no '.env'."
    if isinstance(exc, openai.APIConnectionError):
        return f"Não foi possível conectar à OpenAI (rede/proxy/certificado): {exc}"
    if isinstance(exc, openai.BadRequestError):
        return f"A OpenAI rejeitou a requisição (arquivo muito grande ou parâmetro inválido): {exc}"
    return f"Erro da API da OpenAI: {exc}"


def evaluate_with_llm(
    model_type: str,
    golden_path: str | Path,
    student: bytes | str | Path,
    *,
    miniworld_name: str | None = None,
    settings: LLMSettings | None = None,
    client: OpenAI | None = None,
) -> LLMReport:
    """Gera o relatório comparando o JSON do aluno com o gabarito via OpenAI.

    ``student`` pode ser o conteúdo bruto (``bytes``) ou o caminho do arquivo.
    ``settings``/``client`` existem para testes; por padrão vêm do ``.env``.
    """
    try:
        golden = load_json_file(golden_path)
        student_data = (
            load_json_bytes(student) if isinstance(student, bytes) else load_json_file(student)
        )
    except ModelFileError as exc:
        raise LLMEvaluationError(str(exc)) from exc

    messages = build_messages(model_type, golden, student_data, miniworld_name=miniworld_name)

    if settings is None:
        settings = LLMSettings.from_env()
    if client is None:
        client = _build_client(settings)

    params: dict[str, Any] = {"model": settings.model, "messages": messages}
    if _supports_temperature(settings.model):
        params["temperature"] = DEFAULT_TEMPERATURE

    try:
        response = client.chat.completions.create(**params)
    except openai.OpenAIError as exc:
        raise LLMEvaluationError(_describe_api_error(exc, settings.model)) from exc

    choice = response.choices[0] if response.choices else None
    content = (choice.message.content if choice and choice.message else None) or ""
    if not content.strip():
        raise LLMEvaluationError("A OpenAI devolveu uma resposta vazia. Tente novamente.")

    report_md = _clean_report(content)
    return LLMReport(markdown=report_md, score=extract_score(report_md), model=settings.model)
