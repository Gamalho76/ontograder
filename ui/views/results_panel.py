"""Coluna direita: abas de resultado e visualização do JSON."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

import flet as ft

from domain.evaluators.structural_evaluator import StructuralResult
from ui import theme
from ui.components.llm_report import build_llm_report
from ui.components.structural_result import build_structural_result


def build_results_panel(
    *,
    result: StructuralResult | None,
    status_message: str,
    status_kind: str,
    report_md: str | None,
    llm_score: float | None,
    json_preview: str,
    on_export: Callable[[], Awaitable[None] | None],
    llm_loading: bool = False,
    llm_error: str | None = None,
    compact: bool = False,
    height: int | None = None,
) -> ft.Container:
    """``compact=True``: altura fixa (``height``), pois o painel fica dentro de uma página rolável."""
    result_view = ft.Column(
        controls=[
            build_structural_result(
                result=result,
                status_message=status_message,
                status_kind=status_kind,
            ),
            build_llm_report(
                report_md=report_md,
                score=llm_score,
                loading=llm_loading,
                error=llm_error,
                on_export=on_export,
            ),
        ],
        spacing=14,
        scroll=ft.ScrollMode.AUTO,
        expand=True,
    )

    json_view = ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(
                    "Visualização do JSON",
                    size=15,
                    weight=ft.FontWeight.W_700,
                    color=theme.TEXT,
                ),
                ft.Container(
                    content=ft.Column(
                        controls=[
                            ft.Text(
                                json_preview or "Selecione um arquivo JSON para visualizar.",
                                size=12,
                                color=theme.TEXT if json_preview else theme.TEXT_MUTED,
                                font_family="Consolas",
                                selectable=True,
                            ),
                        ],
                        scroll=ft.ScrollMode.AUTO,
                        expand=True,
                    ),
                    expand=True,
                    padding=ft.Padding.all(14),
                    bgcolor=theme.SURFACE_ALT,
                    border=ft.Border.all(1, theme.BORDER),
                    border_radius=ft.BorderRadius.all(10),
                ),
            ],
            spacing=12,
            expand=True,
        ),
        expand=True,
        padding=ft.Padding.only(top=8),
    )

    tabs = ft.Tabs(
        length=2,
        selected_index=0,
        expand=True,
        content=ft.Column(
            expand=True,
            controls=[
                ft.TabBar(
                    tabs=[
                        ft.Tab(label="Resultado da Avaliação"),
                        ft.Tab(label="Visualização do JSON"),
                    ],
                    indicator_color=theme.ACCENT,
                    label_color=theme.ACCENT,
                    unselected_label_color=theme.TEXT_MUTED,
                    divider_color=theme.BORDER,
                ),
                ft.TabBarView(
                    expand=True,
                    controls=[result_view, json_view],
                ),
            ],
        ),
    )

    return ft.Container(
        expand=not compact,
        height=height if compact else None,
        content=tabs,
        padding=ft.Padding.all(20),
        bgcolor=theme.SURFACE,
        border=ft.Border.all(1, theme.BORDER),
        border_radius=ft.BorderRadius.all(14),
        margin=(
            ft.Margin.only(left=16, right=16, bottom=16)
            if compact
            else ft.Margin.only(right=16, top=16, bottom=16)
        ),
    )
