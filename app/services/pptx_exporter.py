import io
import logging
from typing import Dict, Any, List
from pptx import Presentation
from pptx.util import Inches, Pt
from pptx.dml.color import RGBColor
from pptx.enum.text import PP_ALIGN, MSO_ANCHOR
from pptx.enum.shapes import MSO_SHAPE

logger = logging.getLogger("devstartbridge.pptx_exporter")


class PptxExporter:
    """Pitch Deck prezentatsiyalarini haqiqiy tahrirlanadigan 16:9 PPTX formatiga eksport qilish."""

    THEME_PALETTES = {
        "cyber_navy": {
            "bg": RGBColor(11, 19, 43),          # #0B132B
            "card_bg": RGBColor(28, 37, 65),     # #1C2541
            "primary": RGBColor(56, 189, 248),   # #38BDF8
            "accent": RGBColor(129, 140, 248),   # #818CF8
            "text": RGBColor(255, 255, 255),
            "text_muted": RGBColor(148, 163, 184), # #94A3B8
        },
        "emerald_fintech": {
            "bg": RGBColor(6, 78, 59),           # #064E3B
            "card_bg": RGBColor(2, 44, 34),      # #022C22
            "primary": RGBColor(52, 211, 153),   # #34D399
            "accent": RGBColor(16, 185, 129),    # #10B981
            "text": RGBColor(255, 255, 255),
            "text_muted": RGBColor(167, 243, 208),
        },
        "sunset_purple": {
            "bg": RGBColor(59, 7, 100),          # #3B0764
            "card_bg": RGBColor(88, 28, 135),    # #581C87
            "primary": RGBColor(244, 114, 182),  # #F472B6
            "accent": RGBColor(192, 132, 252),   # #C084FC
            "text": RGBColor(255, 255, 255),
            "text_muted": RGBColor(233, 213, 255),
        },
        "corporate_clean": {
            "bg": RGBColor(15, 23, 42),          # #0F172A
            "card_bg": RGBColor(30, 41, 59),     # #1E293B
            "primary": RGBColor(96, 165, 250),   # #60A5FA
            "accent": RGBColor(56, 189, 248),
            "text": RGBColor(255, 255, 255),
            "text_muted": RGBColor(148, 163, 184),
        },
        "minimal_monochrome": {
            "bg": RGBColor(24, 24, 27),          # #18181B
            "card_bg": RGBColor(39, 39, 42),     # #27272A
            "primary": RGBColor(244, 244, 245),
            "accent": RGBColor(161, 161, 170),
            "text": RGBColor(255, 255, 255),
            "text_muted": RGBColor(113, 113, 122),
        },
        "neo_neon": {
            "bg": RGBColor(24, 0, 46),           # #18002E
            "card_bg": RGBColor(45, 0, 82),      # #2D0052
            "primary": RGBColor(244, 63, 94),    # #F43F5E
            "accent": RGBColor(56, 189, 248),
            "text": RGBColor(255, 255, 255),
            "text_muted": RGBColor(226, 232, 240),
        },
    }

    @classmethod
    def export(cls, presentation_data: Dict[str, Any]) -> io.BytesIO:
        """PPTX faylini xotirada generatsiya qilish va BytesIO qaytarish."""
        prs = Presentation()
        # 16:9 Widescreen o'lchamlari: 13.333 x 7.5 dyuym
        prs.slide_width = Inches(13.333)
        prs.slide_height = Inches(7.5)

        # Blank slide layout (index 6 odatda bo'sh slayd)
        blank_slide_layout = prs.slide_layouts[6]

        theme_name = presentation_data.get("theme", "cyber_navy")
        palette = cls.THEME_PALETTES.get(theme_name, cls.THEME_PALETTES["cyber_navy"])
        slides_data = presentation_data.get("slides", [])

        for idx, slide_item in enumerate(slides_data):
            slide = prs.slides.add_slide(blank_slide_layout)
            cls._render_slide(slide, slide_item, idx, len(slides_data), palette)

        pptx_stream = io.BytesIO()
        prs.save(pptx_stream)
        pptx_stream.seek(0)
        return pptx_stream

    @classmethod
    def _render_slide(
        cls,
        slide,
        data: Dict[str, Any],
        index: int,
        total: int,
        palette: Dict[str, RGBColor],
    ):
        """Bitta 16:9 slaydni tahrirlanadigan shakllar va matnlar bilan to'ldirish."""
        # 1. Orqa fon (Background rectangle)
        bg = slide.shapes.add_shape(
            MSO_SHAPE.RECTANGLE, Inches(0), Inches(0), Inches(13.333), Inches(7.5)
        )
        bg.fill.solid()
        bg.fill.fore_color.rgb = palette["bg"]
        bg.line.fill.background()

        # 2. Slayd kategoriyasi / indeksi (Top Header)
        cat_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.4), Inches(11.7), Inches(0.4))
        tf_cat = cat_box.text_frame
        tf_cat.word_wrap = True
        p_cat = tf_cat.paragraphs[0]
        layout_name = data.get("layout", "slide").upper()
        p_cat.text = f"PITCH DECK 2026 • {layout_name} ({index + 1}/{total})"
        p_cat.font.size = Pt(11)
        p_cat.font.bold = True
        p_cat.font.color.rgb = palette["primary"]

        # 3. Slayd Sarlavhasi (Title)
        title_box = slide.shapes.add_textbox(Inches(0.8), Inches(0.8), Inches(11.7), Inches(1.1))
        tf_title = title_box.text_frame
        tf_title.word_wrap = True
        p_title = tf_title.paragraphs[0]
        p_title.text = data.get("title", "")
        p_title.font.size = Pt(28)
        p_title.font.bold = True
        p_title.font.color.rgb = palette["text"]

        # 4. Quyi sarlavha (Subtitle)
        subtitle = data.get("subtitle", "")
        if subtitle:
            sub_box = slide.shapes.add_textbox(Inches(0.8), Inches(1.8), Inches(11.7), Inches(0.6))
            tf_sub = sub_box.text_frame
            tf_sub.word_wrap = True
            p_sub = tf_sub.paragraphs[0]
            p_sub.text = subtitle
            p_sub.font.size = Pt(14)
            p_sub.font.color.rgb = palette["text_muted"]

        # 5. Slayd tarkibi (Bullets va Stats)
        bullets = data.get("bullets", []) or []
        stats = data.get("stats", []) or []

        # Bullets Chap ustunda
        if bullets:
            bullet_box = slide.shapes.add_textbox(Inches(0.8), Inches(2.6), Inches(7.2), Inches(3.8))
            tf_bullet = bullet_box.text_frame
            tf_bullet.word_wrap = True

            for b_idx, bullet in enumerate(bullets):
                p_b = tf_bullet.add_paragraph() if b_idx > 0 else tf_bullet.paragraphs[0]
                p_b.text = f"•  {bullet}"
                p_b.font.size = Pt(15)
                p_b.font.color.rgb = palette["text"]
                p_b.space_after = Pt(14)

        # Stats / Metrikalar O'ng ustunda
        if stats:
            stats_start_x = Inches(8.3)
            stat_w = Inches(4.2)
            for s_idx, stat in enumerate(stats[:3]):
                stat_y = Inches(2.6 + s_idx * 1.25)
                # Karta foni
                card = slide.shapes.add_shape(
                    MSO_SHAPE.ROUNDED_RECTANGLE, stats_start_x, stat_y, stat_w, Inches(1.05)
                )
                card.fill.solid()
                card.fill.fore_color.rgb = palette["card_bg"]
                card.line.color.rgb = palette["primary"]
                card.line.width = Pt(1.5)

                # Karta ichidagi matn
                card_tf = card.text_frame
                card_tf.word_wrap = True
                card_tf.vertical_anchor = MSO_ANCHOR.MIDDLE

                # Qiymat (Masalan $100K)
                p_val = card_tf.paragraphs[0]
                p_val.text = str(stat.get("value", ""))
                p_val.font.size = Pt(20)
                p_val.font.bold = True
                p_val.font.color.rgb = palette["primary"]
                p_val.alignment = PP_ALIGN.CENTER

                # Label (Masalan Bozor hajmi)
                p_lbl = card_tf.add_paragraph()
                p_lbl.text = str(stat.get("label", ""))
                p_lbl.font.size = Pt(11)
                p_lbl.font.color.rgb = palette["text_muted"]
                p_lbl.alignment = PP_ALIGN.CENTER

        # 6. Pastki brending chizig'i (Footer)
        ft_box = slide.shapes.add_textbox(Inches(0.8), Inches(6.8), Inches(11.7), Inches(0.4))
        tf_ft = ft_box.text_frame
        p_ft = tf_ft.paragraphs[0]
        p_ft.text = "DevStartBridge AI Engine • Maxfiy Taqdimot"
        p_ft.font.size = Pt(10)
        p_ft.font.color.rgb = palette["text_muted"]

        # 7. Speaker Notes (Spiker eslatmalari)
        speaker_notes = data.get("speaker_notes", "")
        if speaker_notes:
            notes_slide = slide.notes_slide
            tf_notes = notes_slide.notes_text_frame
            tf_notes.text = speaker_notes
