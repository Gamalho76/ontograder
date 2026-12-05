"""Coluna esquerda: configuração e envio da submissão."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

import flet as ft

from config import APP_SUBTITLE, APP_TITLE
from miniworlds.base_miniworld import MiniworldConfig
from ui import theme
from ui.components.file_upload import build_file_upload
from ui.components.minimundo_selector import build_minimundo_selector
from ui.components.model_type_selector import build_model_type_selector

LOGO_SRC = "logo.png"  # arquivo em assets/
LOGO_MAX_WIDTH = 230


def _header(width: int) -> ft.Control:
    return ft.Column(
        controls=[
            ft.Image(
                src=LOGO_SRC,
                width=min(width, LOGO_MAX_WIDTH),
                fit=ft.BoxFit.CONTAIN,
                semantics_label="Logo do AutoGrader",
            ),
            ft.Text(APP_TITLE, size=22, weight=ft.FontWeight.BOLD, color=theme.TEXT),
            ft.Text(APP_SUBTITLE, size=13, color=theme.TEXT_MUTED),
        ],
        spacing=6,
    )


def _action_button(
    *,
    label: str,
    icon: ft.Control | None,
    enabled: bool,
    primary: bool,
    on_click: Callable | None,
    dimmed: bool | None = None,
) -> ft.Container:
    """Botão de ação: ``primary`` = dourado sólido; senão contorno dourado."""
    if enabled and primary:
        bgcolor, border, text_color = theme.ACCENT, theme.ACCENT, theme.ON_ACCENT
    elif enabled:
        bgcolor, border, text_color = theme.ACCENT_SOFT, theme.ACCENT, theme.TEXT
    else:
        bgcolor, border, text_color = theme.SURFACE_ALT, theme.BORDER, theme.TEXT_MUTED
    if dimmed is None:
        dimmed = not enabled

    controls: list[ft.Control] = []
    if icon is not None:
        controls.append(icon)
    controls.append(ft.Text(label, size=15, weight=ft.FontWeight.W_700, color=text_color))

    return ft.Container(
        content=ft.Row(
            controls=controls,
            alignment=ft.MainAxisAlignment.CENTER,
            vertical_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=10,
        ),
        height=48,
        alignment=ft.Alignment.CENTER,
        bgcolor=bgcolor,
        border=ft.Border.all(1.5, border),
        border_radius=ft.BorderRadius.all(10),
        ink=enabled,
        opacity=0.6 if dimmed else 1,
        # Handlers async são passados direto (o Flet os aguarda); desabilitado => None.
        on_click=on_click if enabled else None,
    )


def build_input_panel(
    *,
    miniworlds: list[MiniworldConfig],
    selected_miniworld: str | None,
    selected_model_type: str,
    available_models: list[str],
    file_name: str | None,
    on_select_miniworld: Callable[[str], None],
    on_change_model_type: Callable[[str], None],
    on_pick_file: Callable[[], Awaitable[None] | None],
    on_evaluate: Callable[[], None],
    can_evaluate: bool,
    on_generate_report: Callable[[], Awaitable[None] | None],
    can_generate_report: bool,
    llm_loading: bool = False,
    compact: bool = False,
    panel_width: int = 420,
) -> ft.Container:
    """``compact=True``: janela estreita, painel ocupa toda a largura e rola junto com a página."""
    inner_width = panel_width - 40  # descontando o padding
    sections: list[ft.Control] = [
        _header(inner_width if not compact else LOGO_MAX_WIDTH),
        ft.Container(height=4),
        build_minimundo_selector(miniworlds, selected_miniworld, on_select_miniworld),
        build_model_type_selector(selected_model_type, on_change_model_type, available_models),
        build_file_upload(file_name, on_pick_file),
    ]

    actions: list[ft.Control] = [
        _action_button(
            label="Avaliar Modelo",
            icon=None,
            enabled=can_evaluate,
            primary=True,
            on_click=lambda e: on_evaluate(),
        ),
        _action_button(
            label="Gerando relatório..." if llm_loading else "Gerar Relatório com IA",
            icon=(
                ft.ProgressRing(width=18, height=18, stroke_width=2, color=theme.ACCENT)
                if llm_loading
                else ft.Icon(
                    ft.Icons.AUTO_AWESOME,
                    size=18,
                    color=theme.ACCENT if can_generate_report else theme.TEXT_MUTED,
                )
            ),
            enabled=can_generate_report,
            primary=False,
            on_click=on_generate_report,
            dimmed=not (can_generate_report or llm_loading),
        ),
    ]

    if compact:
        return ft.Container(
            content=ft.Column(controls=[*sections, *actions], spacing=16),
            padding=ft.Padding.all(20),
            bgcolor=theme.BG,
        )

    # Modo largo: o conteúdo rola se a janela for baixa; os botões ficam fixos no rodapé.
    return ft.Container(
        width=panel_width,
        content=ft.Column(
            controls=[
                ft.Column(controls=sections, spacing=16, scroll=ft.ScrollMode.AUTO, expand=True),
                ft.Column(controls=actions, spacing=12),
            ],
            spacing=16,
            expand=True,
        ),
        padding=ft.Padding.all(20),
        bgcolor=theme.BG,
    )
