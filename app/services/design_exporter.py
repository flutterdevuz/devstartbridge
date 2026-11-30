import os
import math
from pathlib import Path
from typing import Dict, Any, List, Optional
from PIL import Image, ImageDraw, ImageFont, ImageColor

# Eksport fayllari saqlanadigan papka
EXPORTS_DIR = Path("exports")
EXPORTS_DIR.mkdir(parents=True, exist_ok=True)


def hex_to_rgba(hex_code: str, opacity: float = 1.0) -> tuple:
    """Hex rang kodini RGBA formatga aylantirish."""
    if not hex_code:
        return (255, 255, 255, int(255 * opacity))
    hex_clean = hex_code.strip().lstrip("#")
    if len(hex_clean) == 3:
        hex_clean = "".join([c * 2 for c in hex_clean])
    if len(hex_clean) == 6:
        r = int(hex_clean[0:2], 16)
        g = int(hex_clean[2:4], 16)
        b = int(hex_clean[4:6], 16)
        return (r, g, b, int(255 * opacity))
    elif len(hex_clean) == 8:
        r = int(hex_clean[0:2], 16)
        g = int(hex_clean[2:4], 16)
        b = int(hex_clean[4:6], 16)
        a = int(hex_clean[6:8], 16)
        return (r, g, b, int(a * opacity))
    return (255, 255, 255, int(255 * opacity))


def create_linear_gradient(width: int, height: int, colors: List[str]) -> Image.Image:
    """2 yoki undan ortiq ranglardan iborat silliq vertikal/diagonal gradient hosil qilish."""
    base = Image.new("RGBA", (width, height))
    draw = ImageDraw.Draw(base)

    if not colors:
        colors = ["#0F172A", "#1E293B"]
    if len(colors) == 1:
        draw.rectangle([0, 0, width, height], fill=hex_to_rgba(colors[0]))
        return base

    c1 = hex_to_rgba(colors[0])
    c2 = hex_to_rgba(colors[1])

    for y in range(height):
        factor = y / max(height - 1, 1)
        r = int(c1[0] + (c2[0] - c1[0]) * factor)
        g = int(c1[1] + (c2[1] - c1[1]) * factor)
        b = int(c1[2] + (c2[2] - c1[2]) * factor)
        a = int(c1[3] + (c2[3] - c1[3]) * factor)
        draw.line([(0, y), (width, y)], fill=(r, g, b, a))

    return base


def render_page_to_image(page_data: Dict[str, Any], canvas_w: int, canvas_h: int) -> Image.Image:
    """Bitta sahifani barcha elementlari bilan Pillow tasviriga chizish."""
    bg_data = page_data.get("background", {})
    bg_type = bg_data.get("type", "color")

    if bg_type == "gradient" and bg_data.get("gradient"):
        canvas = create_linear_gradient(canvas_w, canvas_h, bg_data["gradient"])
    else:
        bg_color = hex_to_rgba(bg_data.get("color", "#0F172A"))
        canvas = Image.new("RGBA", (canvas_w, canvas_h), bg_color)

    draw = ImageDraw.Draw(canvas)

    elements = page_data.get("elements", [])
    # Elementlarni zIndex bo'yicha tartiblaymiz
    sorted_elements = sorted(elements, key=lambda e: e.get("zIndex", 1))

    for el in sorted_elements:
        el_type = el.get("type")
        x = int(el.get("x", 0))
        y = int(el.get("y", 0))
        w = int(el.get("width", 100))
        h = int(el.get("height", 100))
        opacity = float(el.get("opacity", 1.0))
        props = el.get("props", {})

        if el_type == "shape":
            shape_type = props.get("shapeType", "rectangle")
            fill_color = hex_to_rgba(props.get("fillColor", "#7D2AE8"), opacity)
            border_color = hex_to_rgba(props.get("borderColor", "#FFFFFF"), opacity)
            border_width = int(props.get("borderWidth", 0))
            corner_radius = int(props.get("cornerRadius", 0))

            if shape_type in ["rectangle", "rounded_rectangle"]:
                if corner_radius > 0:
                    draw.rounded_rectangle(
                        [x, y, x + w, y + h],
                        radius=corner_radius,
                        fill=fill_color,
                        outline=border_color if border_width > 0 else None,
                        width=border_width,
                    )
                else:
                    draw.rectangle(
                        [x, y, x + w, y + h],
                        fill=fill_color,
                        outline=border_color if border_width > 0 else None,
                        width=border_width,
                    )
            elif shape_type == "circle":
                draw.ellipse(
                    [x, y, x + w, y + h],
                    fill=fill_color,
                    outline=border_color if border_width > 0 else None,
                    width=border_width,
                )
            elif shape_type in ["line", "arrow"]:
                draw.line(
                    [(x, y + h // 2), (x + w, y + h // 2)],
                    fill=fill_color,
                    width=max(border_width, 4),
                )
                if shape_type == "arrow":
                    # Strelka uchi
                    arrow_size = 12
                    draw.polygon(
                        [(x + w, y + h // 2), (x + w - arrow_size, y + h // 2 - arrow_size // 2), (x + w - arrow_size, y + h // 2 + arrow_size // 2)],
                        fill=fill_color,
                    )

        elif el_type == "text":
            text = props.get("text", "Matn")
            text_color = hex_to_rgba(props.get("color", "#FFFFFF"), opacity)
            font_size = int(props.get("fontSize", 24))

            # Tizimdagi fontni yuklashga urinish
            try:
                font = ImageFont.truetype("arial.ttf", font_size)
            except Exception:
                try:
                    font = ImageFont.truetype("DejaVuSans.ttf", font_size)
                except Exception:
                    font = ImageFont.load_default()

            draw.text((x, y), text, fill=text_color, font=font)

        elif el_type == "icon":
            icon_name = props.get("iconName", "star")
            icon_color = hex_to_rgba(props.get("color", "#00C4CC"), opacity)
            # Standart chiroyli belgi doirasi va markaziy ramz
            draw.ellipse([x, y, x + w, y + h], fill=icon_color)

    return canvas


def export_design_document(
    design_id: int,
    document_data: Dict[str, Any],
    export_format: str = "pdf",
    page_index: int = 0,
    all_pages: bool = False,
) -> str:
    """
    Dizayn hujjatini server tomonda Pillow orqali yuqori sifatli
    PNG, JPG yoki ko'p sahifali PDF formatiga eksport qilish.
    """
    canvas_w = int(document_data.get("width", 1920))
    canvas_h = int(document_data.get("height", 1080))
    pages = document_data.get("pages", [])

    if not pages:
        pages = [{"background": {"color": "#0F172A"}, "elements": []}]

    export_format = export_format.lower().strip()
    if export_format not in ["png", "jpg", "jpeg", "pdf"]:
        export_format = "pdf"

    rendered_images = []

    if all_pages or export_format == "pdf":
        for p in pages:
            img = render_page_to_image(p, canvas_w, canvas_h)
            rendered_images.append(img.convert("RGB"))
    else:
        target_idx = max(0, min(page_index, len(pages) - 1))
        img = render_page_to_image(pages[target_idx], canvas_w, canvas_h)
        rendered_images.append(img.convert("RGB"))

    filename = f"design_{design_id}_{os.urandom(4).hex()}.{export_format if export_format != 'jpeg' else 'jpg'}"
    output_path = EXPORTS_DIR / filename

    if export_format == "pdf":
        if len(rendered_images) == 1:
            rendered_images[0].save(output_path, "PDF", resolution=150.0)
        else:
            rendered_images[0].save(
                output_path,
                "PDF",
                resolution=150.0,
                save_all=True,
                append_images=rendered_images[1:],
            )
    elif export_format in ["jpg", "jpeg"]:
        rendered_images[0].save(output_path, "JPEG", quality=95)
    else:
        rendered_images[0].save(output_path, "PNG")

    return f"/exports/{filename}"
