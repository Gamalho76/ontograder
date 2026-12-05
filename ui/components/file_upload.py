"""Zona de upload do JSON do estudante."""

from __future__ import annotations

from collections.abc import Awaitable, Callable

import flet as ft

from ui import theme


def build_file_upload(
    file_name: str | None,
    on_pick: Callable[[], Awaitable[None] | None],
) -> ft.Container:
    drop_zone = ft.Container(
        content=ft.Column(
            controls=[
                ft.Icon(ft.Icons.UPLOAD_FILE, size=36, color=theme.TEXT_MUTED),
                ft.Text(
                    "Clique para selecionar o arquivo .json\n(ERDPlus ou Visual Paradigm)",
                    size=12,
                    color=theme.TEXT_MUTED,
                    text_align=ft.TextAlign.CENTER,
                ),
            ],
            horizontal_alignment=ft.CrossAxisAlignment.CENTER,
            spacing=8,
        ),
        height=120,
        alignment=ft.Alignment.CENTER,
        bgcolor=theme.SURFACE_ALT,
        border=ft.Border.all(1.5, theme.BORDER_SOFT),
        border_radius=ft.BorderRadius.all(12),
        ink=True,
        # Handler async passado direto: o Flet o aguarda. Um lambda devolveria a
        # corrotina sem executá-la.
        on_click=on_pick,
    )

    status: ft.Control
    if file_name:
        status = ft.Container(
            content=ft.Row(
                controls=[
                    ft.Icon(ft.Icons.INSERT_DRIVE_FILE, size=18, color=theme.TEXT_MUTED),
                    ft.Text(file_name, size=12, color=theme.TEXT, expand=True),
                    ft.Icon(ft.Icons.CHECK_CIRCLE, size=18, color=theme.SUCCESS),
                ],
                spacing=10,
                vertical_alignment=ft.CrossAxisAlignment.CENTER,
            ),
            padding=ft.Padding.symmetric(horizontal=12, vertical=10),
            bgcolor=theme.SURFACE_ALT,
            border=ft.Border.all(1, theme.BORDER),
            border_radius=ft.BorderRadius.all(20),
        )
    else:
        status = ft.Text(
            "Nenhum arquivo selecionado",
            size=12,
            color=theme.TEXT_MUTED,
        )

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(
                    "3. Envie o arquivo JSON do estudante",
                    size=14,
                    weight=ft.FontWeight.W_600,
                    color=theme.TEXT,
                ),
                drop_zone,
                status,
            ],
            spacing=10,
        )
    )
