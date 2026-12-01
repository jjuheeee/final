
from io import BytesIO
from pathlib import Path
from xml.sax.saxutils import escape

from reportlab.lib import colors
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.platypus import (
    SimpleDocTemplate,
    Paragraph,
    Spacer,
    Table,
    TableStyle
)
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont


ROOT = Path(__file__).resolve().parent
FONT_DIR = ROOT / "assets" / "fonts"


def prepare_fonts():

    registered = pdfmetrics.getRegisteredFontNames()

    for name, filename in [
        ("DBDRegular", "NanumGothic-Regular.ttf"),
        ("DBDBold", "NanumGothic-Bold.ttf")
    ]:

        if name not in registered:

            pdfmetrics.registerFont(
                TTFont(
                    name,
                    str(FONT_DIR / filename)
                )
            )


def create_report_pdf(report):

    prepare_fonts()

    buffer = BytesIO()

    doc = SimpleDocTemplate(
        buffer,
        pagesize=A4,
        rightMargin=42,
        leftMargin=42,
        topMargin=48,
        bottomMargin=48,
        title="DBD LAB Personal Report",
        author="DBD LAB"
    )

    purple = colors.HexColor("#79549D")
    dark = colors.HexColor("#211B29")
    muted = colors.HexColor("#716B78")
    light = colors.HexColor("#F3EFF8")

    title_style = ParagraphStyle(
        "DBDTitle",
        fontName="DBDBold",
        fontSize=26,
        leading=33,
        textColor=colors.white
    )

    subtitle_style = ParagraphStyle(
        "DBDSubtitle",
        fontName="DBDRegular",
        fontSize=9,
        leading=14,
        textColor=colors.HexColor("#D9C9EA")
    )

    heading_style = ParagraphStyle(
        "DBDHeading",
        fontName="DBDBold",
        fontSize=18,
        leading=26,
        textColor=dark,
        spaceAfter=10,
        keepWithNext=True,
        wordWrap="CJK"
    )

    section_style = ParagraphStyle(
        "DBDSection",
        fontName="DBDBold",
        fontSize=12,
        leading=18,
        textColor=purple,
        spaceBefore=14,
        spaceAfter=5,
        keepWithNext=True,
        wordWrap="CJK"
    )

    body_style = ParagraphStyle(
        "DBDBody",
        fontName="DBDRegular",
        fontSize=10,
        leading=17,
        textColor=dark,
        spaceAfter=5,
        wordWrap="CJK"
    )

    small_style = ParagraphStyle(
        "DBDSmall",
        fontName="DBDRegular",
        fontSize=8,
        leading=13,
        textColor=muted,
        wordWrap="CJK"
    )

    metric_style = ParagraphStyle(
        "DBDMetric",
        fontName="DBDBold",
        fontSize=19,
        leading=26,
        textColor=dark,
        wordWrap="CJK"
    )

    def para(text, style=body_style):

        text = escape(str(text))
        text = text.replace(chr(10), "<br/>")

        return Paragraph(text, style)

    story = []

    # 브랜드 헤더

    banner = Table(
        [[[
            para("DBD LAB", title_style),
            para(
                "PERSONAL PERFORMANCE REPORT",
                subtitle_style
            )
        ]]],
        colWidths=[doc.width]
    )

    banner.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), dark),
        ("LEFTPADDING", (0, 0), (-1, -1), 18),
        ("RIGHTPADDING", (0, 0), (-1, -1), 18),
        ("TOPPADDING", (0, 0), (-1, -1), 18),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 18)
    ]))

    story.append(banner)
    story.append(Spacer(1, 22))

    story.append(
        para(
            "개인 맞춤형 플레이 분석 보고서",
            heading_style
        )
    )

    # 분석 모드와 데이터 출처

    story.append(para(report[1], small_style))
    story.append(para(report[2], small_style))
    story.append(Spacer(1, 12))

    # 핵심 지표 카드

    cards = []

    for item in report[3:5]:

        label, separator, value = item.partition(":")

        cards.append([
            para(label.strip(), small_style),
            para(value.strip(), metric_style)
        ])

    metrics = Table(
        [cards],
        colWidths=[doc.width / 2] * 2
    )

    metrics.setStyle(TableStyle([
        ("BACKGROUND", (0, 0), (-1, -1), light),
        ("BOX", (0, 0), (-1, -1), 0.5,
         colors.HexColor("#DDD4E7")),
        ("INNERGRID", (0, 0), (-1, -1), 0.5,
         colors.HexColor("#DDD4E7")),
        ("VALIGN", (0, 0), (-1, -1), "TOP"),
        ("LEFTPADDING", (0, 0), (-1, -1), 14),
        ("TOPPADDING", (0, 0), (-1, -1), 13),
        ("BOTTOMPADDING", (0, 0), (-1, -1), 13)
    ]))

    story.append(metrics)
    story.append(Spacer(1, 10))

    # 기존 분석 결과를 섹션별로 구성

    items = report[6:]

    section_number = 1

    for i in range(0, len(items), 3):

        title = items[i]

        if not title:
            continue

        message = (
            items[i + 1]
            if i + 1 < len(items)
            else ""
        )

        story.append(
            para(
                f"{section_number:02d}. {title}",
                section_style
            )
        )

        story.append(para(message))

        section_number += 1

    story.append(Spacer(1, 12))

    story.append(
        para("분석 기준 및 한계", section_style)
    )

    story.append(para(
        "본 리포트는 사용자가 기록한 경기 데이터를 "
        "기반으로 생성된 규칙 기반 분석 결과입니다. "
        "공식 게임 평균이나 통계적 유의성을 의미하지 않으며, "
        "성과 차이가 인과관계를 입증하지는 않습니다.",
        small_style
    ))

    # 페이지 하단 브랜드 및 페이지 번호

    def footer(canvas, document):

        width, height = A4

        canvas.setStrokeColor(
            colors.HexColor("#DDD4E7")
        )

        canvas.line(
            42, 34, width - 42, 34
        )

        canvas.setFont("DBDRegular", 8)
        canvas.setFillColor(muted)

        canvas.drawString(
            42, 22,
            "DBD LAB | PERSONAL ANALYTICS"
        )

        canvas.drawRightString(
            width - 42, 22,
            f"{document.page:02d}"
        )

    doc.build(
        story,
        onFirstPage=footer,
        onLaterPages=footer
    )

    return buffer.getvalue()
