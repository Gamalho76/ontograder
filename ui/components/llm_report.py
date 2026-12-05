"""Painel da Abordagem 2 (relatório semântico via LLM)."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

import flet as ft

from ui import theme

REPORT_HEIGHT = 480


def _muted(text: str) -> ft.Text:
    return ft.Text(text, color=theme.TEXT_MUTED, size=13)


def build_llm_report(
    *,
    report_md: str | None = None,
    score: float | None = None,
    loading: bool = False,
    error: str | None = None,
    on_export: Callable[[], Awaitable[None] | None] | None = None,
) -> ft.Container:
    body_height: int | None = None
    if loading:
        report_body: ft.Control = ft.Row(
            controls=[
                ft.ProgressRing(width=18, height=18, stroke_width=2, color=theme.ACCENT),
                _muted("Gerando o relatório com a IA... isso pode levar de 20 a 90 segundos."),
            ],
            spacing=12,
        )
        badge = ft.Text("Processando", size=12, color=theme.ACCENT)
    elif error:
        report_body = ft.Text(error, color=theme.DANGER, size=13, selectable=True)
        badge = ft.Text("Falha", size=12, color=theme.DANGER)
    elif report_md:
        body_height = REPORT_HEIGHT
        report_body = ft.Column(
            controls=[
                ft.Markdown(
                    value=report_md,
                    selectable=True,
                    extension_set=ft.MarkdownExtensionSet.GITHUB_WEB,
                )
            ],
            scroll=ft.ScrollMode.AUTO,
            expand=True,
        )
        badge = ft.Text(
            f"Nota IA: {score:.1f}/10 — Relatório Pronto" if score is not None else "Relatório Pronto",
            size=12,
            weight=ft.FontWeight.W_600,
            color=theme.SUCCESS,
        )
    else:
        report_body = _muted(
            "Selecione o arquivo do estudante e clique em \"Gerar Relatório com IA\" "
            "para comparar com o gabarito."
        )
        badge = ft.Text("Aguardando", size=12, color=theme.TEXT_MUTED)

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        ft.Text(
                            "Abordagem 2: Relatório com IA",
                            size=15,
                            weight=ft.FontWeight.W_700,
                            color=theme.TEXT,
                            expand=True,
                        ),
                        badge,
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Text(
                    "Relatório Semântico & Expressividade",
                    size=13,
                    color=theme.TEXT_MUTED,
                ),
                ft.Container(
                    content=report_body,
                    padding=ft.Padding.all(14),
                    bgcolor=theme.SURFACE_ALT,
                    border=ft.Border.all(1, theme.BORDER),
                    border_radius=ft.BorderRadius.all(10),
                    height=body_height,
                ),
                ft.Row(
                    controls=[
                        ft.OutlinedButton(
                            content="Exportar Relatório",
                            icon=ft.Icons.DOWNLOAD,
                            expand=True,
                            height=42,
                            style=ft.ButtonStyle(
                                color=theme.TEXT,
                                side=ft.BorderSide(1, theme.BORDER_SOFT),
                            ),
                            # Handler async passado direto (o Flet o aguarda).
                            on_click=on_export,
                            disabled=not report_md or loading,
                        )
                    ]
                ),
            ],
            spacing=12,
        ),
        padding=ft.Padding.all(16),
        bgcolor=theme.SURFACE,
        border=ft.Border.all(1, theme.BORDER),
        border_radius=ft.BorderRadius.all(12),
    )
