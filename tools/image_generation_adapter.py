from __future__ import annotations

import csv
import json
import os
import re
from dataclasses import dataclass
from pathlib import Path
from typing import Any

from PIL import Image, ImageDraw, ImageFont


DEFAULT_WIDTH = 1000
DEFAULT_HEIGHT = 1500


@dataclass(frozen=True)
class ImageGenerationConfig:
    provider: str
    model: str
    width: int = DEFAULT_WIDTH
    height: int = DEFAULT_HEIGHT

    @classmethod
    def from_env(cls) -> "ImageGenerationConfig":
        return cls(
            provider=os.getenv("PINTEREST_IMAGE_PROVIDER", "local_pillow"),
            model=os.getenv("PINTEREST_IMAGE_MODEL", "local-pinterest-pin-renderer-v1"),
            width=int(os.getenv("PINTEREST_IMAGE_WIDTH", str(DEFAULT_WIDTH))),
            height=int(os.getenv("PINTEREST_IMAGE_HEIGHT", str(DEFAULT_HEIGHT))),
        )


@dataclass(frozen=True)
class PinConcept:
    pin_id: str
    output_name: str
    concept_name: str
    title: str
    description: str
    cta: str
    primary_keyword: str
    secondary_keywords: str
    hashtags: str


@dataclass(frozen=True)
class GeneratedImage:
    pin_id: str
    image_path: Path
    title: str
    description: str
    cta: str
    primary_keyword: str
    secondary_keywords: str
    hashtags: str
    width: int
    height: int
    provider: str
    model: str
    reference_image_path: Path | None


class ImageGenerationError(RuntimeError):
    pass


class ImageGenerationAdapter:
    def __init__(self, config: ImageGenerationConfig | None = None) -> None:
        self.config = config or ImageGenerationConfig.from_env()

    def generate(self, concepts: list[PinConcept], reference_image: Path | None, output_dir: Path) -> list[GeneratedImage]:
        if self.config.provider != "local_pillow":
            raise ImageGenerationError(
                "No configured adapter is available for provider "
                f"{self.config.provider!r}. Set PINTEREST_IMAGE_PROVIDER=local_pillow "
                "or add a provider implementation with credentials supplied by environment."
            )

        renderer = LocalPillowPinterestRenderer(self.config)
        return renderer.generate(concepts, reference_image, output_dir)


class LocalPillowPinterestRenderer:
    def __init__(self, config: ImageGenerationConfig) -> None:
        self.config = config
        self.fonts = FontSet()

    def generate(self, concepts: list[PinConcept], reference_image: Path | None, output_dir: Path) -> list[GeneratedImage]:
        output_dir.mkdir(parents=True, exist_ok=True)
        reference = Image.open(reference_image).convert("RGB") if reference_image and reference_image.exists() else None
        crops = self._reference_crops(reference)
        generated: list[GeneratedImage] = []

        for index, concept in enumerate(concepts):
            image = self._render_concept(concept, index, crops)
            image_path = output_dir / concept.output_name
            image.save(image_path, format="PNG", optimize=True)
            generated.append(
                GeneratedImage(
                    pin_id=concept.pin_id,
                    image_path=image_path,
                    title=concept.title,
                    description=concept.description,
                    cta=concept.cta,
                    primary_keyword=concept.primary_keyword,
                    secondary_keywords=concept.secondary_keywords,
                    hashtags=concept.hashtags,
                    width=image.width,
                    height=image.height,
                    provider=self.config.provider,
                    model=self.config.model,
                    reference_image_path=reference_image,
                )
            )

        return generated

    def _render_concept(self, concept: PinConcept, index: int, crops: list[Image.Image]) -> Image.Image:
        width, height = self.config.width, self.config.height
        img = Image.new("RGB", (width, height), "#fbfbf7")
        draw = ImageDraw.Draw(img)
        green = "#557319"
        dark_green = "#385411"
        black = "#151515"
        pale_green = "#eef4df"
        yellow = "#f3c94b"

        if index == 0:
            self._layout_table_grid(img, draw, concept, crops, green, black, pale_green)
        elif index == 1:
            self._layout_hero_plate(img, draw, concept, crops, green, black, yellow)
        elif index == 2:
            self._layout_weekly_planner(img, draw, concept, crops, dark_green, black, pale_green)
        else:
            self._layout_photo_grid(img, draw, concept, crops, green, black)

        self._footer(draw, concept.cta, width, height, green)
        return img

    def _layout_table_grid(self, img: Image.Image, draw: ImageDraw.ImageDraw, concept: PinConcept, crops: list[Image.Image], green: str, black: str, pale_green: str) -> None:
        width, _ = img.size
        self._headline(draw, concept.title, 72, 52, width - 144, green, black)
        y = 300
        row_h = 145
        ideas = ["Eggs + Spinach", "Avocado Eggs", "Yogurt Bowl", "Egg Muffins", "Cottage Cheese", "Omelet"]
        for i, idea in enumerate(ideas):
            x = 70 if i % 2 == 0 else 520
            y_i = y + (i // 2) * (row_h + 26)
            draw.rounded_rectangle((x, y_i, x + 410, y_i + row_h), radius=24, fill=pale_green, outline="#d6dfc4", width=3)
            self._paste_crop(img, crops, i, (x + 18, y_i + 18, 152, 108))
            draw.text((x + 185, y_i + 42), idea, font=self.fonts.body_bold(31), fill=black)
        draw.text((95, 1050), "Clean keto breakfast inspiration for weekly planning", font=self.fonts.body(34), fill=black)

    def _layout_hero_plate(self, img: Image.Image, draw: ImageDraw.ImageDraw, concept: PinConcept, crops: list[Image.Image], green: str, black: str, yellow: str) -> None:
        width, _ = img.size
        draw.rectangle((0, 0, width, 280), fill=green)
        self._centered_multiline(draw, concept.title, (80, 54, width - 80, 240), self.fonts.title(62), "#ffffff", spacing=8)
        self._paste_crop(img, crops, 1, (120, 340, 760, 480), rounded=True)
        draw.rounded_rectangle((105, 875, 895, 1085), radius=28, fill="#ffffff", outline="#d8decf", width=4)
        for idx, item in enumerate(["Eggs", "Avocado", "Spinach", "Yogurt", "Cottage Cheese"]):
            x = 150 + (idx % 3) * 245
            y = 920 + (idx // 3) * 80
            draw.ellipse((x, y, x + 32, y + 32), fill=yellow)
            draw.text((x + 48, y - 4), item, font=self.fonts.body_bold(32), fill=black)

    def _layout_weekly_planner(self, img: Image.Image, draw: ImageDraw.ImageDraw, concept: PinConcept, crops: list[Image.Image], green: str, black: str, pale_green: str) -> None:
        width, _ = img.size
        self._headline(draw, concept.title, 64, 48, width - 128, green, black)
        days = ["Mon", "Tue", "Wed", "Thu", "Fri", "Sat", "Sun"]
        ideas = ["Egg plate", "Avocado bowl", "Yogurt cup", "Omelet", "Egg muffins", "Cottage bowl", "Spinach eggs"]
        y = 285
        for i, (day, idea) in enumerate(zip(days, ideas)):
            y_i = y + i * 105
            fill = "#ffffff" if i % 2 else pale_green
            draw.rounded_rectangle((80, y_i, 920, y_i + 82), radius=18, fill=fill, outline="#d4dcc7", width=2)
            draw.text((112, y_i + 20), day, font=self.fonts.body_bold(30), fill=green)
            draw.text((245, y_i + 20), idea, font=self.fonts.body(31), fill=black)
            self._paste_crop(img, crops, i, (760, y_i + 10, 118, 62))
        draw.text((110, 1065), "Beginner-friendly breakfast planning", font=self.fonts.body_bold(36), fill=black)

    def _layout_photo_grid(self, img: Image.Image, draw: ImageDraw.ImageDraw, concept: PinConcept, crops: list[Image.Image], green: str, black: str) -> None:
        width, _ = img.size
        draw.rectangle((0, 0, width, 260), fill="#ffffff")
        self._centered_multiline(draw, concept.title, (70, 42, width - 70, 220), self.fonts.title(60), green, spacing=6)
        labels = ["Eggs", "Avocado", "Yogurt", "Omelet", "Spinach", "Cottage"]
        for i, label in enumerate(labels):
            x = 80 + (i % 2) * 430
            y = 310 + (i // 2) * 235
            self._paste_crop(img, crops, i, (x, y, 380, 165), rounded=True)
            draw.rounded_rectangle((x, y + 140, x + 380, y + 205), radius=18, fill="#ffffff")
            draw.text((x + 25, y + 158), label, font=self.fonts.body_bold(32), fill=black)

    def _footer(self, draw: ImageDraw.ImageDraw, cta: str, width: int, height: int, green: str) -> None:
        draw.rectangle((0, height - 150, width, height), fill=green)
        draw.text((width // 2, height - 95), cta.upper(), font=self.fonts.body_bold(44), fill="#ffffff", anchor="mm")

    def _headline(self, draw: ImageDraw.ImageDraw, text: str, x: int, y: int, max_width: int, green: str, black: str) -> None:
        match = re.match(r"^(\d+)\s+(.*)$", text)
        if match:
            number, rest = match.groups()
            draw.text((x, y - 6), number, font=self.fonts.title(140), fill=green)
            self._wrapped(draw, rest, x + 230, y + 18, max_width - 230, self.fonts.title(55), black, line_gap=4)
        else:
            self._wrapped(draw, text, x, y, max_width, self.fonts.title(60), green, line_gap=6)

    def _reference_crops(self, reference: Image.Image | None) -> list[Image.Image]:
        if reference is None:
            return [self._placeholder_food(i) for i in range(8)]

        w, h = reference.size
        left_x = (int(w * 0.32), int(w * 0.55))
        right_x = (int(w * 0.76), int(w * 0.97))
        row_ys = [
            (int(h * 0.235), int(h * 0.285)),
            (int(h * 0.315), int(h * 0.365)),
            (int(h * 0.395), int(h * 0.445)),
            (int(h * 0.475), int(h * 0.525)),
            (int(h * 0.555), int(h * 0.605)),
            (int(h * 0.635), int(h * 0.685)),
            (int(h * 0.755), int(h * 0.805)),
            (int(h * 0.835), int(h * 0.885)),
        ]
        boxes = []
        for index, (top, bottom) in enumerate(row_ys):
            x1, x2 = left_x if index % 2 == 0 else right_x
            boxes.append((x1, top, x2, bottom))
        return [reference.crop(box) for box in boxes]

    def _paste_crop(self, img: Image.Image, crops: list[Image.Image], index: int, rect: tuple[int, int, int, int], rounded: bool = False) -> None:
        x, y, w, h = rect
        crop = crops[index % len(crops)].resize((w, h), Image.Resampling.LANCZOS)
        if not rounded:
            img.paste(crop, (x, y))
            return
        mask = Image.new("L", (w, h), 0)
        mask_draw = ImageDraw.Draw(mask)
        mask_draw.rounded_rectangle((0, 0, w, h), radius=28, fill=255)
        img.paste(crop, (x, y), mask)

    def _placeholder_food(self, index: int) -> Image.Image:
        colors = ["#f4d35e", "#7aa95c", "#f7f4e7", "#d9b26f", "#8bbf62", "#f0ead2"]
        img = Image.new("RGB", (300, 170), "#ffffff")
        draw = ImageDraw.Draw(img)
        draw.ellipse((25, 18, 275, 152), fill="#f7f7f2", outline="#d8d8cf", width=4)
        draw.ellipse((80, 50, 145, 115), fill=colors[index % len(colors)])
        draw.ellipse((155, 48, 220, 113), fill=colors[(index + 1) % len(colors)])
        return img

    def _wrapped(self, draw: ImageDraw.ImageDraw, text: str, x: int, y: int, max_width: int, font: ImageFont.FreeTypeFont, fill: str, line_gap: int = 0) -> int:
        lines = wrap_text(draw, text, font, max_width)
        for line in lines:
            draw.text((x, y), line, font=font, fill=fill)
            y += font.size + line_gap
        return y

    def _centered_multiline(self, draw: ImageDraw.ImageDraw, text: str, box: tuple[int, int, int, int], font: ImageFont.FreeTypeFont, fill: str, spacing: int = 0) -> None:
        x1, y1, x2, y2 = box
        lines = wrap_text(draw, text, font, x2 - x1)
        total_h = len(lines) * font.size + max(0, len(lines) - 1) * spacing
        y = y1 + ((y2 - y1) - total_h) // 2
        for line in lines:
            draw.text(((x1 + x2) // 2, y), line, font=font, fill=fill, anchor="ma")
            y += font.size + spacing


class FontSet:
    def __init__(self) -> None:
        self._candidates = [
            Path("C:/Windows/Fonts/arialbd.ttf"),
            Path("C:/Windows/Fonts/arial.ttf"),
            Path("C:/Windows/Fonts/calibrib.ttf"),
        ]

    def title(self, size: int) -> ImageFont.FreeTypeFont:
        return self._font(size, bold=True)

    def body_bold(self, size: int) -> ImageFont.FreeTypeFont:
        return self._font(size, bold=True)

    def body(self, size: int) -> ImageFont.FreeTypeFont:
        return self._font(size, bold=False)

    def _font(self, size: int, bold: bool) -> ImageFont.FreeTypeFont:
        preferred = [p for p in self._candidates if ("bd" in p.name.lower()) == bold]
        for path in preferred + self._candidates:
            if path.exists():
                return ImageFont.truetype(str(path), size=size)
        return ImageFont.load_default(size=size)


def wrap_text(draw: ImageDraw.ImageDraw, text: str, font: ImageFont.FreeTypeFont, max_width: int) -> list[str]:
    words = text.split()
    lines: list[str] = []
    current = ""
    for word in words:
        candidate = f"{current} {word}".strip()
        if draw.textbbox((0, 0), candidate, font=font)[2] <= max_width:
            current = candidate
        else:
            if current:
                lines.append(current)
            current = word
    if current:
        lines.append(current)
    return lines


def load_concepts(metadata_csv: Path, limit: int = 4) -> list[PinConcept]:
    concepts: list[PinConcept] = []
    with metadata_csv.open(newline="", encoding="utf-8") as handle:
        for index, row in enumerate(csv.DictReader(handle), start=1):
            if index > limit:
                break
            concepts.append(
                PinConcept(
                    pin_id=row.get("pin_id") or f"PIN{index:03d}",
                    output_name=f"PIN{index:03d}.png",
                    concept_name=row.get("concept_name", ""),
                    title=row.get("title") or row.get("pin_title", ""),
                    description=row.get("description") or row.get("pin_description", ""),
                    cta=row.get("cta", "Save this idea"),
                    primary_keyword=row.get("primary_keyword") or row.get("target_keyword", ""),
                    secondary_keywords=row.get("secondary_keywords", ""),
                    hashtags=row.get("hashtags", ""),
                )
            )
    if not concepts:
        raise ImageGenerationError(f"No concepts found in {metadata_csv}")
    return concepts


def find_reference_image(job_dir: Path) -> Path | None:
    context_path = job_dir / "QUICK_MODE_CONTEXT.json"
    if context_path.exists():
        context = json.loads(context_path.read_text(encoding="utf-8"))
        screenshot_path = context.get("visual_access", {}).get("screenshot_path")
        if screenshot_path:
            candidate = Path(screenshot_path)
            if not candidate.is_absolute():
                candidate = job_dir.parents[1] / candidate
            if candidate.exists():
                return candidate

    screenshot_dir = job_dir / "inputs" / "screenshots"
    for pattern in ("*.png", "*.jpg", "*.jpeg"):
        matches = sorted(screenshot_dir.glob(pattern))
        if matches:
            return matches[0]
    return None


def write_manifest(job_dir: Path, images: list[GeneratedImage]) -> tuple[Path, Path]:
    outputs_dir = job_dir / "outputs"
    csv_path = outputs_dir / "phase2_image_manifest.csv"
    json_path = outputs_dir / "phase2_image_manifest.json"
    rows = [
        {
            "pin_id": image.pin_id,
            "image_path": str(image.image_path.relative_to(job_dir.parents[1])).replace("\\", "/"),
            "title": image.title,
            "description": image.description,
            "cta": image.cta,
            "primary_keyword": image.primary_keyword,
            "secondary_keywords": image.secondary_keywords,
            "hashtags": image.hashtags,
            "width": image.width,
            "height": image.height,
            "provider": image.provider,
            "model": image.model,
        }
        for image in images
    ]

    with csv_path.open("w", newline="", encoding="utf-8") as handle:
        writer = csv.DictWriter(handle, fieldnames=list(rows[0].keys()))
        writer.writeheader()
        writer.writerows(rows)

    json_path.write_text(
        json.dumps(
            {
                "schema_version": 1,
                "images": rows,
                "reference_image_path": (
                    str(images[0].reference_image_path.relative_to(job_dir.parents[1])).replace("\\", "/")
                    if images and images[0].reference_image_path
                    else None
                ),
            },
            indent=2,
        )
        + "\n",
        encoding="utf-8",
    )
    return csv_path, json_path
