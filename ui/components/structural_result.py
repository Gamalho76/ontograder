"""Cards e score da Abordagem 1 (avaliação estrutural)."""

from __future__ import annotations

import flet as ft

from domain.evaluators.structural_evaluator import StructuralResult
from ui import theme

_STATUS_COLORS = {
    "info": theme.TEXT_MUTED,
    "success": theme.SUCCESS,
    "warning": theme.WARNING,
    "error": theme.DANGER,
}


def _metric_card(title: str, lines: list[tuple[str, int]], total: int) -> ft.Container:
    controls: list[ft.Control] = [
        ft.Text(title, size=13, weight=ft.FontWeight.W_700, color=theme.TEXT),
    ]
    controls.extend(
        ft.Text(f"{label}: {count}", size=12, color=theme.TEXT_MUTED) for label, count in lines
    )
    controls.append(
        ft.Text(f"Pontuação: {total}", size=12, weight=ft.FontWeight.W_600, color=theme.TEXT)
    )
    return ft.Container(
        expand=True,
        content=ft.Column(controls=controls, spacing=4),
        padding=ft.Padding.all(14),
        bgcolor=theme.SURFACE_ALT,
        border=ft.Border.all(1, theme.BORDER),
        border_radius=ft.BorderRadius.all(10),
    )


def _breakdown(result: StructuralResult) -> ft.Control:
    header = ft.Row(
        controls=[
            ft.Text("Quesito", size=11, color=theme.TEXT_MUTED, expand=True),
            ft.Text("Aluno / Gabarito", size=11, color=theme.TEXT_MUTED, width=110),
            ft.Text("Atingido", size=11, color=theme.TEXT_MUTED, width=64, text_align=ft.TextAlign.RIGHT),
        ],
    )
    rows: list[ft.Control] = [header]
    for metric in result.metrics:
        full = metric.percent >= 100
        rows.append(
            ft.Row(
                controls=[
                    ft.Text(metric.label, size=12, color=theme.TEXT, expand=True),
                    ft.Text(
                        f"{metric.student_count} / {metric.golden_count}",
                        size=12,
                        color=theme.TEXT_MUTED,
                        width=110,
                    ),
                    ft.Text(
                        f"{metric.percent:.0f}%",
                        size=12,
                        weight=ft.FontWeight.W_600,
                        color=theme.SUCCESS if full else theme.WARNING,
                        width=64,
                        text_align=ft.TextAlign.RIGHT,
                    ),
                ],
            )
        )
    return ft.Container(
        content=ft.Column(controls=rows, spacing=6),
        padding=ft.Padding.all(12),
        bgcolor=theme.SURFACE_ALT,
        border=ft.Border.all(1, theme.BORDER),
        border_radius=ft.BorderRadius.all(10),
    )


def build_structural_result(
    *,
    result: StructuralResult | None = None,
    status_message: str = "Aguardando avaliação.",
    status_kind: str = "info",
) -> ft.Container:
    status = ft.Text(
        status_message,
        size=11,
        color=_STATUS_COLORS.get(status_kind, theme.TEXT_MUTED),
    )

    if result is None:
        body: ft.Control = ft.Column(
            controls=[
                ft.Container(
                    content=ft.Text(
                        "Execute a avaliação para ver a comparação estrutural.",
                        color=theme.TEXT_MUTED,
                        size=13,
                    ),
                    padding=ft.Padding.symmetric(vertical=24),
                    alignment=ft.Alignment.CENTER,
                ),
                status,
            ],
            spacing=4,
        )
    else:
        score = result.score
        golden_lines = [(m.label, m.golden_count) for m in result.metrics]
        student_lines = [(m.label, m.student_count) for m in result.metrics]
        body = ft.Column(
            controls=[
                ft.Row(
                    controls=[
                        _metric_card("Golden Reference", golden_lines, result.golden_total),
                        _metric_card("Student Upload", student_lines, result.student_total),
                    ],
                    spacing=12,
                ),
                ft.Container(height=8),
                ft.Row(
                    controls=[
                        ft.Stack(
                            controls=[
                                ft.ProgressRing(
                                    value=score,
                                    width=78,
                                    height=78,
                                    stroke_width=7,
                                    color=theme.SUCCESS,
                                    bgcolor=theme.BORDER,
                                ),
                                ft.Container(
                                    width=78,
                                    height=78,
                                    alignment=ft.Alignment.CENTER,
                                    content=ft.Text(
                                        f"{result.percent}%",
                                        size=16,
                                        weight=ft.FontWeight.BOLD,
                                        color=theme.TEXT,
                                    ),
                                ),
                            ],
                        ),
                        ft.Column(
                            expand=True,
                            spacing=8,
                            controls=[
                                ft.Text(
                                    "de correspondência estrutural",
                                    size=13,
                                    color=theme.TEXT_MUTED,
                                ),
                                ft.ProgressBar(
                                    value=score,
                                    color=theme.SUCCESS,
                                    bgcolor=theme.BORDER,
                                    height=8,
                                    border_radius=ft.BorderRadius.all(8),
                                ),
                                status,
                            ],
                        ),
                    ],
                    spacing=16,
                    vertical_alignment=ft.CrossAxisAlignment.CENTER,
                ),
                ft.Container(height=4),
                _breakdown(result),
            ],
            spacing=4,
        )

    return ft.Container(
        content=ft.Column(
            controls=[
                ft.Text(
                    "Abordagem 1: Avaliação Estrutural",
                    size=15,
                    weight=ft.FontWeight.W_700,
                    color=theme.TEXT,
                ),
                body,
            ],
            spacing=12,
        ),
        padding=ft.Padding.all(16),
        bgcolor=theme.SURFACE,
        border=ft.Border.all(1, theme.BORDER),
        border_radius=ft.BorderRadius.all(12),
    )
