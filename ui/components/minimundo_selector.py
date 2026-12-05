"""Lista de seleção de minimundos."""

from __future__ import annotations

from collections.abc import Callable

import flet as ft

from config import MODEL_SHORT_NAMES
from miniworlds.base_miniworld import MiniworldConfig
from ui import theme


def build_minimundo_selector(
    miniworlds: list[MiniworldConfig],
    selected_id: str | None,
    on_select: Callable[[str], None],
) -> ft.Container:
    items: list[ft.Control] = []

    for mw in miniworlds:
        selected = mw.id == selected_id
        models = " · ".join(MODEL_SHORT_NAMES[m] for m in mw.available_models)
        items.append(
            ft.Container(
                content=ft.Row(
                    controls=[
                        ft.Text(
                            mw.name,
                            expand=True,
                            color=theme.TEXT if selected else theme.TEXT_MUTED,
                            size=13,
                            weight=ft.FontWeight.W_600 if selected else ft.FontWeight.W_400,
                        ),
                        ft.Text(
                            models,
                            size=11,
                            color=theme.ACCENT if selected else theme.TEXT_MUTED,
                        ),
                    ],
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                    spacing=8,
                ),
                padding=ft.Padding.symmetric(horizontal=14, vertical=12),
                bgcolor=theme.ACCENT_SOFT if selected else theme.SURFACE_ALT,
                border=ft.Border.all(1, theme.ACCENT if selected else theme.BORDER),
                border_radius=ft.BorderRadius.all(8),
                ink=True,
                on_click=lambda e, mid=mw.id: on_select(mid),
            )
        )

    if not items:
        items.append(
            ft.Text(
                "Nenhum minimundo encontrado em miniworlds/ (adicione golden_er.json "
                "ou golden_ontouml.json).",
                size=12,
                color=theme.WARNING,
            )
        )

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(
                    "1. Escolha o Minimundo",
                    size=14,
                    weight=ft.FontWeight.W_600,
                    color=theme.TEXT,
                ),
                ft.Container(
                    content=ft.Column(controls=items, spacing=8),
                    padding=ft.Padding.all(10),
                    bgcolor=theme.SURFACE,
                    border=ft.Border.all(1, theme.BORDER),
                    border_radius=ft.BorderRadius.all(12),
                ),
            ],
            spacing=10,
        )
    )
