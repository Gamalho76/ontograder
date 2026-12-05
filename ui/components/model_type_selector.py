"""Seletor de modalidade ER / OntoUML."""

from __future__ import annotations

from collections.abc import Callable, Iterable

import flet as ft

from config import MODEL_TYPES
from miniworlds.base_miniworld import MODEL_ER, MODEL_ONTOUML
from ui import theme


def build_model_type_selector(
    selected: str,
    on_change: Callable[[str], None],
    available: Iterable[str] = (MODEL_ER, MODEL_ONTOUML),
) -> ft.Container:
    available = set(available)

    def _chip(key: str) -> ft.Container:
        is_selected = selected == key
        enabled = key in available
        return ft.Container(
            expand=True,
            content=ft.Text(
                MODEL_TYPES[key],
                size=12,
                text_align=ft.TextAlign.CENTER,
                color=theme.ON_ACCENT if is_selected else theme.TEXT_MUTED,
                weight=ft.FontWeight.W_700 if is_selected else ft.FontWeight.W_400,
            ),
            padding=ft.Padding.symmetric(horizontal=10, vertical=12),
            bgcolor=theme.ACCENT if is_selected else theme.SURFACE_ALT,
            border=ft.Border.all(1, theme.ACCENT if is_selected else theme.BORDER),
            border_radius=ft.BorderRadius.all(8),
            alignment=ft.Alignment.CENTER,
            ink=enabled,
            opacity=1 if enabled else 0.4,
            tooltip=None if enabled else "Este minimundo não possui gabarito para este tipo.",
            on_click=(lambda e, k=key: on_change(k)) if enabled else None,
        )

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(
                    "2. Tipo de Modelo",
                    size=14,
                    weight=ft.FontWeight.W_600,
                    color=theme.TEXT,
                ),
                ft.Row(
                    controls=[_chip(MODEL_ER), _chip(MODEL_ONTOUML)],
                    spacing=10,
                ),
            ],
            spacing=10,
        )
    )
