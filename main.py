"""Ponto de entrada da interface Flet do AutoGrader."""

from __future__ import annotations

import asyncio
import json
import logging
from dataclasses import dataclass
from pathlib import Path

import flet as ft

from config import APP_TITLE, load_miniworlds
from domain.evaluators.llm_evaluator import (
    LLMEvaluationError,
    LLMReport,
    evaluate_with_llm,
)
from domain.evaluators.structural_evaluator import (
    EvaluationError,
    StructuralResult,
    evaluate_structural,
)
from domain.parsers.json_loader import ModelFileError, decode_bytes, load_json_bytes
from miniworlds.base_miniworld import MODEL_ONTOUML, MiniworldConfig
from ui import theme
from ui.views.input_panel import build_input_panel
from ui.views.results_panel import build_results_panel

log = logging.getLogger(__name__)

STATUS_NO_FILE = "Selecione o arquivo JSON do estudante."
STATUS_READY = "Arquivo carregado com sucesso. Pronto para avaliação."
PREVIEW_LIMIT = 200_000  # caracteres exibidos na aba "Visualização do JSON"
ASSETS_DIR = Path(__file__).resolve().parent / "assets"
WINDOW_ICON = "icon.ico"  # relativo a ASSETS_DIR (o Flet usa só no Windows)
COMPACT_BREAKPOINT = 1000  # abaixo desta largura (px) os painéis são empilhados


@dataclass
class AppState:
    miniworld_id: str | None = None
    model_type: str = MODEL_ONTOUML
    file_name: str | None = None
    file_bytes: bytes | None = None
    json_preview: str = ""
    result: StructuralResult | None = None
    status_message: str = STATUS_NO_FILE
    status_kind: str = "info"
    # Abordagem 2 (relatório via LLM)
    llm_report: LLMReport | None = None
    llm_error: str | None = None
    llm_loading: bool = False
    llm_request_id: int = 0  # invalida respostas de requisições antigas
    layout_key: tuple[bool, int, int] | None = None  # último layout renderizado


def make_json_preview(raw: bytes) -> str:
    """Texto formatado do JSON; se inválido, devolve o conteúdo bruto truncado."""
    try:
        text = json.dumps(load_json_bytes(raw), indent=2, ensure_ascii=False)
    except ModelFileError:
        try:
            text = decode_bytes(raw)
        except ModelFileError:
            return ""
    if len(text) > PREVIEW_LIMIT:
        text = text[:PREVIEW_LIMIT] + "\n... (conteúdo truncado)"
    return text


def main(page: ft.Page) -> None:
    page.title = APP_TITLE
    page.theme_mode = ft.ThemeMode.DARK
    page.theme = ft.Theme(color_scheme_seed=theme.ACCENT)
    page.dark_theme = ft.Theme(color_scheme_seed=theme.ACCENT)
    page.bgcolor = theme.BG
    page.padding = 0
    # Tamanho "restaurado" (ao sair do modo maximizado); a janela abre maximizada.
    page.window.width = 1280
    page.window.height = 820
    page.window.min_width = 480
    page.window.min_height = 560
    page.window.icon = WINDOW_ICON
    page.window.maximized = True

    miniworlds = load_miniworlds()
    state = AppState()
    if miniworlds:
        state.miniworld_id = miniworlds[0].id
        state.model_type = miniworlds[0].available_models[0]

    root = ft.Container(expand=True)

    # ------------------------------------------------------------------ helpers
    def current_miniworld() -> MiniworldConfig | None:
        return next((mw for mw in miniworlds if mw.id == state.miniworld_id), None)

    def available_models() -> list[str]:
        mw = current_miniworld()
        return mw.available_models if mw else []

    def can_evaluate() -> bool:
        mw = current_miniworld()
        return bool(state.file_bytes and mw and mw.golden_path(state.model_type))

    def can_generate_report() -> bool:
        return can_evaluate() and not state.llm_loading

    def clear_llm() -> None:
        """Descarta o relatório da IA (contexto mudou) e ignora requisição em andamento."""
        state.llm_request_id += 1
        state.llm_report = None
        state.llm_error = None
        state.llm_loading = False

    def set_status(message: str, kind: str = "info") -> None:
        state.status_message = message
        state.status_kind = kind

    def reset_status() -> None:
        if state.file_bytes:
            set_status(STATUS_READY, "success")
        else:
            set_status(STATUS_NO_FILE, "info")

    def notify(message: str) -> None:
        page.show_dialog(
            ft.SnackBar(
                content=ft.Text(message, color=theme.TEXT),
                bgcolor=theme.SURFACE_ALT,
                open=True,
            )
        )

    # ------------------------------------------------------------------ layout responsivo
    def compute_layout() -> tuple[bool, int, int]:
        """(compacto?, largura do painel esquerdo, altura do painel de resultados no modo compacto)."""
        width = page.width or 1280
        height = page.height or 820
        compact = width < COMPACT_BREAKPOINT
        panel_width = max(340, min(460, round(width * 0.30 / 10) * 10))
        results_height = max(560, round((height - 32) / 40) * 40)
        return compact, panel_width, results_height

    # ------------------------------------------------------------------ render
    def render() -> None:
        compact, panel_width, results_height = compute_layout()
        state.layout_key = (compact, panel_width, results_height if compact else 0)

        input_panel = build_input_panel(
            miniworlds=miniworlds,
            selected_miniworld=state.miniworld_id,
            selected_model_type=state.model_type,
            available_models=available_models(),
            file_name=state.file_name,
            on_select_miniworld=on_select_miniworld,
            on_change_model_type=on_change_model_type,
            on_pick_file=on_pick_file,
            on_evaluate=on_evaluate,
            can_evaluate=can_evaluate(),
            on_generate_report=on_generate_report,
            can_generate_report=can_generate_report(),
            llm_loading=state.llm_loading,
            compact=compact,
            panel_width=panel_width,
        )
        results_panel = build_results_panel(
            result=state.result,
            status_message=state.status_message,
            status_kind=state.status_kind,
            report_md=state.llm_report.markdown if state.llm_report else None,
            llm_score=state.llm_report.score if state.llm_report else None,
            json_preview=state.json_preview,
            on_export=on_export,
            llm_loading=state.llm_loading,
            llm_error=state.llm_error,
            compact=compact,
            height=results_height,
        )

        if compact:
            # Janela estreita: painéis empilhados e a página inteira rola.
            root.content = ft.Column(
                expand=True,
                spacing=0,
                scroll=ft.ScrollMode.AUTO,
                controls=[input_panel, results_panel],
            )
        else:
            root.content = ft.Row(
                expand=True,
                spacing=0,
                vertical_alignment=ft.CrossAxisAlignment.STRETCH,
                controls=[input_panel, results_panel],
            )
        page.update()

    def on_resize(e: ft.Event) -> None:
        compact, panel_width, results_height = compute_layout()
        key = (compact, panel_width, results_height if compact else 0)
        if key != state.layout_key:  # só refaz a tela quando o layout realmente muda
            render()

    def on_keyboard(e: ft.KeyboardEvent) -> None:
        # F11 alterna tela cheia real (sem barra de título); Esc sai dela.
        if e.key == "F11":
            page.window.full_screen = not page.window.full_screen
            page.update()
        elif e.key == "Escape" and page.window.full_screen:
            page.window.full_screen = False
            page.update()

    # ------------------------------------------------------------------ handlers
    def on_select_miniworld(miniworld_id: str) -> None:
        state.miniworld_id = miniworld_id
        state.result = None
        clear_llm()
        models = available_models()
        if models and state.model_type not in models:
            state.model_type = models[0]
        reset_status()
        render()

    def on_change_model_type(model_type: str) -> None:
        state.model_type = model_type
        state.result = None
        clear_llm()
        reset_status()
        render()

    async def on_pick_file() -> None:
        files = await ft.FilePicker().pick_files(
            allow_multiple=False,
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["json", "erdplus"],
            with_data=True,
        )
        if not files:
            return

        selected = files[0]
        raw = selected.bytes
        if raw is None and selected.path:
            try:
                raw = Path(selected.path).read_bytes()
            except OSError:
                raw = None

        state.result = None
        clear_llm()
        if not raw:
            state.file_name = None
            state.file_bytes = None
            state.json_preview = ""
            set_status(f"Não foi possível ler o arquivo '{selected.name}'.", "error")
            render()
            return

        state.file_name = selected.name
        state.file_bytes = raw
        state.json_preview = make_json_preview(raw)
        set_status(STATUS_READY, "success")
        render()

    def on_evaluate() -> None:
        mw = current_miniworld()
        if not state.file_bytes:
            notify("Selecione um arquivo JSON antes de avaliar.")
            return
        golden_path = mw.golden_path(state.model_type) if mw else None
        if mw is None or golden_path is None:
            set_status("Este minimundo não possui gabarito para o tipo de modelo escolhido.", "error")
            render()
            return

        try:
            state.result = evaluate_structural(
                state.model_type,
                golden_path,
                state.file_bytes,
                mw.weights_for(state.model_type),
            )
        except EvaluationError as exc:
            state.result = None
            set_status(str(exc), "error")
        except Exception:  # noqa: BLE001 - a UI não deve cair por erro inesperado
            log.exception("Falha inesperada na avaliação estrutural")
            state.result = None
            set_status("Erro inesperado ao avaliar o modelo. Veja o console para detalhes.", "error")
        else:
            set_status(
                f"Avaliação concluída: {state.result.student_total} de "
                f"{state.result.golden_total} pontos do gabarito.",
                "success",
            )
        render()

    async def on_generate_report() -> None:
        mw = current_miniworld()
        golden_path = mw.golden_path(state.model_type) if mw else None
        if state.llm_loading or not state.file_bytes or mw is None or golden_path is None:
            return

        clear_llm()
        state.llm_loading = True
        request_id = state.llm_request_id
        render()

        report: LLMReport | None = None
        error: str | None = None
        try:
            # A chamada à API é bloqueante: roda em outra thread para não travar a UI.
            report = await asyncio.to_thread(
                evaluate_with_llm,
                state.model_type,
                golden_path,
                state.file_bytes,
                miniworld_name=mw.name,
            )
        except LLMEvaluationError as exc:
            error = str(exc)
        except Exception:  # noqa: BLE001 - a UI não deve cair por erro inesperado
            log.exception("Falha inesperada ao gerar o relatório com a IA")
            error = "Erro inesperado ao gerar o relatório. Veja o console para detalhes."

        if request_id != state.llm_request_id:
            return  # contexto mudou durante a chamada: descarta a resposta antiga
        state.llm_loading = False
        state.llm_report = report
        state.llm_error = error
        render()

    async def on_export() -> None:
        if not state.llm_report:
            return
        data = state.llm_report.markdown.encode("utf-8")
        stem = Path(state.file_name or "aluno").stem
        path = await ft.FilePicker().save_file(
            dialog_title="Exportar relatório",
            file_name=f"relatorio_{stem}.md",
            file_type=ft.FilePickerFileType.CUSTOM,
            allowed_extensions=["md"],
            src_bytes=data,
        )
        if not path:
            return  # usuário cancelou
        try:
            Path(path).write_bytes(data)
        except OSError:
            notify("Não foi possível salvar o relatório no local escolhido.")
        else:
            notify(f"Relatório salvo em: {path}")

    page.on_resize = on_resize
    page.on_keyboard_event = on_keyboard
    page.add(root)
    render()


if __name__ == "__main__":
    ft.run(main, assets_dir=str(ASSETS_DIR))
