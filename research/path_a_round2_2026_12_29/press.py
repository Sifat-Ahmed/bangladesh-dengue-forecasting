"""Typeset the revised manuscript from Markdown and the checked figure files."""

import re
from pathlib import Path
from typing import Literal
from xml.sax.saxutils import escape

from reportlab import rl_config
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_CENTER, TA_JUSTIFY, TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.utils import ImageReader
from reportlab.pdfbase import pdfmetrics
from reportlab.pdfbase.ttfonts import TTFont
from reportlab.pdfgen.canvas import Canvas
from reportlab.platypus import Paragraph, Table, TableStyle

HERE = Path(__file__).resolve().parent
W, H = A4
INK = HexColor("#152633")
NAVY = HexColor("#123c50")
TEAL = HexColor("#01695f")
GREY = HexColor("#4a616e")
TINT = HexColor("#e6f0f0")
LINE = HexColor("#abc2c6")


def register() -> None:
    for font, name in [
        ("TNR", "times"),
        ("TNRB", "timesbd"),
        ("TNRI", "timesi"),
        ("TNRBI", "timesbi"),
        ("Sans", "arial"),
        ("SansB", "arialbd"),
    ]:
        pdfmetrics.registerFont(TTFont(font, "C:/Windows/Fonts/" + name + ".ttf"))
    pdfmetrics.registerFontFamily(
        "TNR", normal="TNR", bold="TNRB", italic="TNRI", boldItalic="TNRBI"
    )


def table(
    c: Canvas, raw: str, x: float, y: float, width: float, short: bool = False
) -> float:
    rows = [
        [v.strip() for v in r.strip("|").split("|")]
        for r in raw.splitlines()
        if "---" not in r
    ]
    num = len(rows[0])
    splits = {
        4: [0.43, 0.23, 0.15, 0.19] if short else [0.52, 0.16, 0.16, 0.16],
        5: [0.36, 0.16, 0.16, 0.16, 0.16],
        6: [0.315, 0.125, 0.14, 0.14, 0.14, 0.14],
        7: [0.325, 0.138, 0.096, 0.11, 0.128, 0.108, 0.095],
    }
    widths = [width * v for v in splits[num]]
    size = 12 if short else 10.2
    for row in rows:
        for k, cell in enumerate(row):
            if (
                pdfmetrics.stringWidth(cell, "TNRB" if row == rows[0] else "TNR", size)
                > widths[k] - 9
            ):
                raise ValueError(f"Narrow column for {cell} ({widths[k]})")
    t = Table(rows, colWidths=widths, rowHeights=19 if short else 19.6)
    t.setStyle(
        TableStyle(
            [
                ("FONTNAME", (0, 0), (-1, -1), "TNR"),
                ("FONTNAME", (0, 0), (-1, 0), "TNRB"),
                ("FONTSIZE", (0, 0), (-1, -1), size),
                ("LEADING", (0, 0), (-1, -1), size + 1.6),
                ("VALIGN", (0, 0), (-1, -1), "MIDDLE"),
                ("TEXTCOLOR", (0, 0), (-1, -1), INK),
                ("LEFTPADDING", (0, 0), (-1, -1), 4),
                ("RIGHTPADDING", (0, 0), (-1, -1), 4),
                (
                    "ROWBACKGROUNDS",
                    (0, 1),
                    (-1, -1),
                    [HexColor("#ffffff"), HexColor("#f5f8f9")],
                ),
                ("BACKGROUND", (0, 0), (-1, 0), TINT),
                ("LINEABOVE", (0, 0), (-1, 0), 0.85, TEAL),
                ("LINEBELOW", (0, 0), (-1, 0), 0.4, LINE),
                ("LINEBELOW", (0, -1), (-1, -1), 0.65, TEAL),
                ("ALIGN", (1, 0), (-1, -1), "RIGHT"),
            ]
        )
    )
    height = t.wrap(width, H)[1]
    t.drawOn(c, x, y - height)
    return y - height - 5


def linked(text: str) -> str:
    s = re.sub(r"\*\*(.+?)\*\*", r"<b>\1</b>", escape(text))
    s = re.sub(
        r"doi:(10\.\d{4,9}/[^ ]+?)(?=\.(?: |$))",
        r'<link color="#15566a" href="https://doi.org/\1">doi:\1</link>',
        s,
    )
    links = {
        "GitHub revision fdab7e07f8d6": "https://github.com/prottoy94/Machine_Learning_Project/tree/fdab7e07f8d6c2bf8c1af03f3c3789db4343d161",
        "2022 Preliminary Report": "https://sid.gov.bd/pages/publications/69403199c4774958d7b45443",
        "2022 National Report": "https://objectstorage.ap-dcc-gazipur-1.oraclecloud15.com/n/axvjbnqprylg/b/V2Ministry/o/office-bbs/2024/12/9ce5bd160bb14a1ab1eabe886adddb9a.pdf#page=91",
        "CC BY 4.0": "https://creativecommons.org/licenses/by/4.0/",
        "DON481": "https://www.who.int/emergencies/disease-outbreak-news/item/2023-DON481",
        "PMID 22885261": "https://pubmed.ncbi.nlm.nih.gov/22885261/",
        "Epidemiological Bulletin 23": "https://cdn.who.int/media/docs/default-source/searo/whe/wherepib/2026_23_searo_epi_bulletin.pdf#page=2",
        "github.com/prottoy94/Machine_Learning_Project": "https://github.com/prottoy94/Machine_Learning_Project/tree/fdab7e07f8d6c2bf8c1af03f3c3789db4343d161",
        "power.larc.nasa.gov/docs/services/api/temporal/daily/": "https://power.larc.nasa.gov/docs/services/api/temporal/daily/",
        "otexts.com/fpp3/tscv.html": "https://otexts.com/fpp3/tscv.html",
        "purl.stanford.edu/xh812zd4638": "https://purl.stanford.edu/xh812zd4638",
    }
    pattern = "|".join(re.escape(k) for k in links)
    return re.sub(
        pattern,
        lambda match: (
            f'<link href="{links[match[0]]}" color="#15566a">{match[0]}</link>'
        ),
        s,
    )


def render(src: Path, dest: Path) -> None:
    register()
    md = src.read_text(encoding="utf8").strip()
    short = src.stem == "AI4DPH"
    margin = 55 if short else 61
    width = W - 2 * margin
    # Avoid a default Helvetica resource in the anonymous PDF. The pinned stubs
    # misdeclare Canvas.initialFontName as numeric. Restore the library default.
    previous_font = rl_config.canvas_basefontname
    try:
        rl_config.canvas_basefontname = "TNR"
        c = Canvas(str(dest), pagesize=A4, invariant=1, initialFontSize=12)
    finally:
        rl_config.canvas_basefontname = previous_font
    c.setTitle(md.splitlines()[0][2:])
    c.setCreator("Research manuscript")
    c.setAuthor("")
    for pg, content in enumerate(md.split("<!-- page -->"), start=1):
        y = H - (43 if short else 61)
        if short:
            c.setFillColor(GREY)
            c.setFont("TNR", 12)
            c.drawCentredString(W / 2, 21, str(pg))
        else:
            c.setFillColor(TEAL)
            c.setFont("SansB", 8)
            c.drawString(margin, H - 35, "DENGUE SURVEILLANCE     /     BANGLADESH")
            c.setFillColor(GREY)
            c.setFont("Sans", 8)
            c.drawRightString(
                W - margin, H - 35, "Research draft     •     30 December 2026"
            )
            c.setStrokeColor(LINE)
            c.line(margin, H - 44, W - margin, H - 44)
            c.line(margin, 40, W - margin, 40)
            c.drawString(margin, 25, "Monthly admissions across eight divisions")
            c.drawRightString(
                W - margin, 25, f"{pg:02d}   /   {len(md.split('<!-- page -->')):02d}"
            )

        def paragraph(value: str, style: str = "body", page_number: int = pg) -> None:
            nonlocal y
            font = "TNR"
            size = 12.0
            leading = (16.5 if page_number == 1 else 13.55) if short else 17.75
            gap = (8 if page_number == 1 else 4.5) if short else 10.2
            shade = INK
            alignment: Literal[0, 1, 4] = TA_JUSTIFY
            if style == "title":
                font = "TNRB"
                size = 12 if short else 21
                leading = 15.5 if short else 23.3
                alignment = TA_CENTER if short else TA_LEFT
                gap = 10
                shade = NAVY
            elif style in {"h2", "h3"}:
                y -= 2 if short else 4
                font = "TNRB" if short else "SansB"
                size = 12 if short else (14 if style == "h2" else 11)
                leading = size + 3
                shade = NAVY if style == "h2" else TEAL
                gap = 3 if short else 5
                alignment = TA_LEFT
            elif style in {"caption", "note"}:
                font = "TNRI" if style == "note" else "TNR"
                size = 12 if short else 10.4
                leading = 13.4 if short else 14.4
                gap = 4 if short else 6
                shade = GREY if style == "note" else NAVY
                alignment = TA_LEFT
            elif style == "ref":
                size = 12 if short else 10.5
                leading = 13.05 if short else 13.9
                gap = 2 if short else 4.6
                alignment = TA_LEFT
            indent = 16 if style == "ref" else 0
            sty = ParagraphStyle(
                style,
                fontName=font,
                fontSize=size,
                leading=leading,
                alignment=alignment,
                textColor=shade,
                leftIndent=indent,
                firstLineIndent=-indent,
            )
            markup = linked(value)
            item = Paragraph(markup, sty)
            y -= item.wrap(width, H)[1]
            item.drawOn(c, margin, y)
            y -= gap

        for z in content.strip().split("\n\n"):
            if z.startswith("# "):
                paragraph(z[2:], "title")
            elif z.startswith("## "):
                paragraph(z[3:], "h2")
            elif z.startswith("### "):
                paragraph(z[4:], "h3")
            elif z.startswith(("**Table ", "**Figure ")):
                paragraph(z, "caption")
            elif z.startswith("*") and not z.startswith("**"):
                paragraph(z[1:-1], "note")
            elif z.startswith("|"):
                y = table(c, z, margin, y, width, short)
            elif z.startswith("!["):
                path = src.parent / z.split("](")[1][:-1]
                picture = ImageReader(str(path))
                w, h = picture.getSize()
                picture_width = width
                height = picture_width * h / w
                y -= height
                c.drawImage(picture, margin, y, width=picture_width, height=height)
                y -= 3
            elif re.match(r"^\d+\. ", z):
                for citation in z.splitlines():
                    paragraph(citation, "ref")
            else:
                paragraph(z)
        print(src.stem, pg, round(y, 1))
        if y < (31 if short else 43):
            raise ValueError(f"Page overflow {pg}: {y}")
        c.showPage()
    c.save()


def render_both(folder: Path) -> None:
    for stem in ("manuscript", "AI4DPH"):
        render(folder / f"{stem}.md", folder / f"{stem}.pdf")


if __name__ == "__main__":
    render_both(HERE)
