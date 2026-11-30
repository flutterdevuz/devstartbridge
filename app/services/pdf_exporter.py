import io
import logging
from typing import Dict, Any, List
from reportlab.lib.colors import HexColor
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import landscape

logger = logging.getLogger("devstartbridge.pdf_exporter")


class PdfExporter:
    """Pitch Deck prezentatsiyalarini professional 16:9 PDF formatiga eksport qilish."""

    THEME_PALETTES = {
        "cyber_navy": {
            "bg": HexColor("#0B132B"),
            "card_bg": HexColor("#1C2541"),
            "primary": HexColor("#38BDF8"),
            "accent": HexColor("#818CF8"),
            "text": HexColor("#FFFFFF"),
            "text_muted": HexColor("#94A3B8"),
            "border": HexColor("#334155"),
        },
        "emerald_fintech": {
            "bg": HexColor("#064E3B"),
            "card_bg": HexColor("#022C22"),
            "primary": HexColor("#34D399"),
            "accent": HexColor("#10B981"),
            "text": HexColor("#FFFFFF"),
            "text_muted": HexColor("#A7F3D0"),
            "border": HexColor("#047857"),
        },
        "sunset_purple": {
            "bg": HexColor("#3B0764"),
            "card_bg": HexColor("#581C87"),
            "primary": HexColor("#F472B6"),
            "accent": HexColor("#C084FC"),
            "text": HexColor("#FFFFFF"),
            "text_muted": HexColor("#E9D5FF"),
            "border": HexColor("#7E22CE"),
        },
        "corporate_clean": {
            "bg": HexColor("#0F172A"),
            "card_bg": HexColor("#1E293B"),
            "primary": HexColor("#60A5FA"),
            "accent": HexColor("#38BDF8"),
            "text": HexColor("#FFFFFF"),
            "text_muted": HexColor("#94A3B8"),
            "border": HexColor("#334155"),
        },
        "minimal_monochrome": {
            "bg": HexColor("#18181B"),
            "card_bg": HexColor("#27272A"),
            "primary": HexColor("#F4F4F5"),
            "accent": HexColor("#A1A1AA"),
            "text": HexColor("#FFFFFF"),
            "text_muted": HexColor("#71717A"),
            "border": HexColor("#3F3F46"),
        },
        "neo_neon": {
            "bg": HexColor("#18002E"),
            "card_bg": HexColor("#2D0052"),
            "primary": HexColor("#F43F5E"),
            "accent": HexColor("#38BDF8"),
            "text": HexColor("#FFFFFF"),
            "text_muted": HexColor("#E2E8F0"),
            "border": HexColor("#6B21A8"),
        },
    }

    # 16:9 Widescreen o'lchamlari (Points: 13.333 in x 7.5 in => 960 x 540 pt)
    WIDTH = 960.0
    HEIGHT = 540.0

    @classmethod
    def export(cls, presentation_data: Dict[str, Any]) -> io.BytesIO:
        """PDF faylini xotirada generatsiya qilish va BytesIO oqimi qaytarish."""
        pdf_stream = io.BytesIO()
        c = canvas.Canvas(pdf_stream, pagesize=(cls.WIDTH, cls.HEIGHT))

        theme_name = presentation_data.get("theme", "cyber_navy")
        palette = cls.THEME_PALETTES.get(theme_name, cls.THEME_PALETTES["cyber_navy"])
        slides_data = presentation_data.get("slides", [])

        if not slides_data:
            # Bo'sh sahifa
            c.setFillColor(palette["bg"])
            c.rect(0, 0, cls.WIDTH, cls.HEIGHT, fill=1, stroke=0)
            c.showPage()
        else:
            for idx, slide_item in enumerate(slides_data):
                cls._render_slide(c, slide_item, idx, len(slides_data), palette)
                c.showPage()

        c.save()
        pdf_stream.seek(0)
        return pdf_stream

    @classmethod
    def _render_slide(
        cls,
        c: canvas.Canvas,
        data: Dict[str, Any],
        index: int,
        total: int,
        palette: Dict[str, HexColor],
    ):
        """Bitta 16:9 slayd sahifasini chizish."""
        layout = data.get("layout", "bullets")
        title = data.get("title", f"Slide {index + 1}")
        subtitle = data.get("subtitle") or ""
        bullets = data.get("bullets") or []
        stats = data.get("stats") or []

        # 1. Fon chizish
        c.setFillColor(palette["bg"])
        c.rect(0, 0, cls.WIDTH, cls.HEIGHT, fill=1, stroke=0)

        # Yuqori bezak chizig'i
        c.setFillColor(palette["primary"])
        c.rect(0, cls.HEIGHT - 4, cls.WIDTH, 4, fill=1, stroke=0)

        # 2. Header / Slayd raqami & Footer
        c.setFillColor(palette["text_muted"])
        c.setFont("Helvetica-Bold", 10)
        c.drawString(40, cls.HEIGHT - 35, f"SLAYD {index + 1} / {total}".upper())
        c.drawRightString(cls.WIDTH - 40, 25, "DevStartBridge Pitch Deck")

        # 3. Layout bo'yicha render
        if layout == "cover":
            cls._render_cover(c, title, subtitle, bullets, palette)
        elif layout == "market":
            cls._render_market(c, title, subtitle, bullets, stats, palette)
        elif layout == "ask":
            cls._render_ask(c, title, subtitle, bullets, stats, palette)
        elif layout in ("stats", "big_number") or len(stats) >= 2:
            cls._render_stats_layout(c, title, subtitle, bullets, stats, palette)
        else:
            cls._render_standard_layout(c, title, subtitle, bullets, stats, palette)

    @classmethod
    def _render_cover(
        cls,
        c: canvas.Canvas,
        title: str,
        subtitle: str,
        bullets: List[str],
        palette: Dict[str, HexColor],
    ):
        """Muqova slaydi."""
        # Markaziy karta
        c.setFillColor(palette["card_bg"])
        c.setStrokeColor(palette["border"])
        c.roundRect(80, 80, cls.WIDTH - 160, cls.HEIGHT - 160, 16, fill=1, stroke=1)

        # Badge
        c.setFillColor(palette["primary"])
        c.setFont("Helvetica-Bold", 12)
        c.drawString(120, cls.HEIGHT - 140, "STARTUP PITCH DECK")

        # Katta Sarlavha
        c.setFillColor(palette["text"])
        c.setFont("Helvetica-Bold", 34)
        c.drawString(120, cls.HEIGHT - 195, title[:48])

        # Kichik tavsif
        if subtitle:
            c.setFillColor(palette["text_muted"])
            c.setFont("Helvetica", 16)
            c.drawString(120, cls.HEIGHT - 235, subtitle[:80])

        # Bullets / Highlights
        if bullets:
            y = cls.HEIGHT - 290
            for bullet in bullets[:3]:
                c.setFillColor(palette["accent"])
                c.circle(130, y + 5, 4, fill=1, stroke=0)
                c.setFillColor(palette["text"])
                c.setFont("Helvetica", 14)
                c.drawString(145, y, bullet[:90])
                y -= 32

    @classmethod
    def _render_market(
        cls,
        c: canvas.Canvas,
        title: str,
        subtitle: str,
        bullets: List[str],
        stats: List[Dict[str, str]],
        palette: Dict[str, HexColor],
    ):
        """Bozor hajmi (TAM / SAM / SOM)."""
        cls._draw_header(c, title, subtitle, palette)

        # 3 ta karta
        default_tiers = [
            ("TAM", "Umumiy erishish mumkin bo'lgan bozor"),
            ("SAM", "Xizmat ko'rsatish mumkin bo'lgan bozor"),
            ("SOM", "Dastlabki erishiladigan maqsad"),
        ]
        card_w = 260
        card_h = 240
        start_x = 70
        y = 120

        for i in range(3):
            x = start_x + i * (card_w + 40)
            c.setFillColor(palette["card_bg"])
            c.setStrokeColor(palette["border"])
            c.roundRect(x, y, card_w, card_h, 12, fill=1, stroke=1)

            tier_label, tier_desc = default_tiers[i]
            stat_val = stats[i].get("value") if i < len(stats) else "$100M+"
            stat_lbl = stats[i].get("label") if i < len(stats) else tier_desc

            # Tier Pill
            c.setFillColor(palette["primary"])
            c.setFont("Helvetica-Bold", 14)
            c.drawString(x + 20, y + card_h - 40, tier_label)

            # Qiymat
            c.setFillColor(palette["text"])
            c.setFont("Helvetica-Bold", 26)
            c.drawString(x + 20, y + card_h - 90, stat_val[:16])

            # Tavsif
            c.setFillColor(palette["text_muted"])
            c.setFont("Helvetica", 11)
            # 2 qatorda yozish
            words = stat_lbl.split()
            line1 = " ".join(words[:4])
            line2 = " ".join(words[4:9])
            c.drawString(x + 20, y + card_h - 130, line1)
            if line2:
                c.drawString(x + 20, y + card_h - 150, line2)

    @classmethod
    def _render_ask(
        cls,
        c: canvas.Canvas,
        title: str,
        subtitle: str,
        bullets: List[str],
        stats: List[Dict[str, str]],
        palette: Dict[str, HexColor],
    ):
        """Investitsiya so'rovi (Ask)."""
        cls._draw_header(c, title, subtitle, palette)

        # Chap tomonda katta so'rov kartasi
        c.setFillColor(palette["card_bg"])
        c.setStrokeColor(palette["border"])
        c.roundRect(60, 110, 360, 260, 14, fill=1, stroke=1)

        c.setFillColor(palette["primary"])
        c.setFont("Helvetica-Bold", 14)
        c.drawString(90, 320, "SO'RALAYOTGAN SARMOYA")

        ask_val = stats[0].get("value", "$300,000") if stats else "$300,000"
        c.setFillColor(palette["text"])
        c.setFont("Helvetica-Bold", 36)
        c.drawString(90, 255, ask_val)

        ask_lbl = stats[0].get("label", "Pre-seed bosqichi / Runway 18 oy") if stats else "Pre-seed bosqichi"
        c.setFillColor(palette["text_muted"])
        c.setFont("Helvetica", 13)
        c.drawString(90, 210, ask_lbl[:40])

        # O'ng tomonda ishlatilish maqsadlari (bullets)
        c.setFillColor(palette["card_bg"])
        c.setStrokeColor(palette["border"])
        c.roundRect(460, 110, 440, 260, 14, fill=1, stroke=1)

        c.setFillColor(palette["accent"])
        c.setFont("Helvetica-Bold", 15)
        c.drawString(490, 325, "Mablag'lar qanday taqsimlanadi?")

        y = 280
        for b in bullets[:4]:
            c.setFillColor(palette["primary"])
            c.circle(500, y + 4, 4, fill=1, stroke=0)
            c.setFillColor(palette["text"])
            c.setFont("Helvetica", 13)
            c.drawString(515, y, b[:55])
            y -= 38

    @classmethod
    def _render_stats_layout(
        cls,
        c: canvas.Canvas,
        title: str,
        subtitle: str,
        bullets: List[str],
        stats: List[Dict[str, str]],
        palette: Dict[str, HexColor],
    ):
        """Stats yoki Big Number layout."""
        cls._draw_header(c, title, subtitle, palette)

        # Bullets chapda
        if bullets:
            y = 310
            for b in bullets[:3]:
                c.setFillColor(palette["primary"])
                c.circle(75, y + 4, 4, fill=1, stroke=0)
                c.setFillColor(palette["text"])
                c.setFont("Helvetica", 13)
                c.drawString(90, y, b[:65])
                y -= 35

        # O'ng tomonda kartochkalar
        stat_items = stats[:3]
        count = len(stat_items) or 1
        card_w = (420 - (count - 1) * 15) / count
        card_h = 160
        y = 150

        for i, s in enumerate(stat_items):
            x = 480 + i * (card_w + 15)
            c.setFillColor(palette["card_bg"])
            c.setStrokeColor(palette["border"])
            c.roundRect(x, y, card_w, card_h, 10, fill=1, stroke=1)

            c.setFillColor(palette["primary"])
            c.setFont("Helvetica-Bold", 22)
            c.drawString(x + 15, y + card_h - 45, s.get("value", "")[:12])

            c.setFillColor(palette["text_muted"])
            c.setFont("Helvetica", 11)
            c.drawString(x + 15, y + card_h - 80, s.get("label", "")[:24])

    @classmethod
    def _render_standard_layout(
        cls,
        c: canvas.Canvas,
        title: str,
        subtitle: str,
        bullets: List[str],
        stats: List[Dict[str, str]],
        palette: Dict[str, HexColor],
    ):
        """Standart bullets / split layout."""
        cls._draw_header(c, title, subtitle, palette)

        # Matn kartasi
        c.setFillColor(palette["card_bg"])
        c.setStrokeColor(palette["border"])
        c.roundRect(60, 100, cls.WIDTH - 120, 270, 12, fill=1, stroke=1)

        y = 310
        for b in bullets[:4]:
            c.setFillColor(palette["primary"])
            c.circle(95, y + 4, 4, fill=1, stroke=0)
            c.setFillColor(palette["text"])
            c.setFont("Helvetica", 14)
            c.drawString(110, y, b[:95])
            y -= 44

    @classmethod
    def _draw_header(
        cls,
        c: canvas.Canvas,
        title: str,
        subtitle: str,
        palette: Dict[str, HexColor],
    ):
        """Slaydning yuqori sarlavha qismi."""
        c.setFillColor(palette["text"])
        c.setFont("Helvetica-Bold", 26)
        c.drawString(60, cls.HEIGHT - 85, title[:60])

        if subtitle:
            c.setFillColor(palette["text_muted"])
            c.setFont("Helvetica", 14)
            c.drawString(60, cls.HEIGHT - 112, subtitle[:90])
