from __future__ import annotations

import argparse
import math
import zipfile
from pathlib import Path

import numpy as np
from PIL import Image, ImageDraw, ImageFont, ImageOps


WORKSPACE = Path(__file__).resolve().parent.parent
DEFAULT_SOURCE_DIR = WORKSPACE / "\u65e0\u76d1\u7763\u805a\u7c7b\u521d\u59cb\u5206\u6790\u7ed3\u679c"
DEFAULT_DEST_DIR = (
    WORKSPACE
    / "iScience\u6295\u7a3f\u6700\u7ec8\u7248"
    / "04_Figures_Final_Transparent"
)
DEFAULT_ZIP_PATH = (
    WORKSPACE
    / "iScience\u6295\u7a3f\u6700\u7ec8\u7248"
    / "iScience_final_transparent_figures.zip"
)

TRANSPARENT = (255, 255, 255, 0)
BLACK = (0, 0, 0, 255)


def load_font(size: int, bold: bool = False) -> ImageFont.ImageFont:
    names = ["arialbd.ttf" if bold else "arial.ttf", "timesbd.ttf" if bold else "times.ttf"]
    for name in names:
        try:
            return ImageFont.truetype(name, size=size)
        except OSError:
            continue
    return ImageFont.load_default()


def make_white_transparent(img: Image.Image) -> Image.Image:
    arr = np.array(img.convert("RGBA"))
    rgb = arr[..., :3].astype(np.int16)
    mx = rgb.max(axis=2)
    mn = rgb.min(axis=2)
    sat = mx - mn
    bright = rgb.mean(axis=2)
    white = (mn >= 242) & (sat <= 28) & (bright >= 245)
    arr[..., 3][white] = 0
    return Image.fromarray(arr, "RGBA")


def trim_alpha(img: Image.Image, margin: int = 20) -> Image.Image:
    img = img.convert("RGBA")
    bbox = img.getchannel("A").getbbox()
    if bbox is None:
        return img
    left, top, right, bottom = bbox
    left = max(0, left - margin)
    top = max(0, top - margin)
    right = min(img.width, right + margin)
    bottom = min(img.height, bottom + margin)
    return img.crop((left, top, right, bottom))


def read_panel(source_dir: Path, name: str, remove_white: bool = False, margin: int = 20) -> Image.Image:
    path = source_dir / name
    if not path.exists():
        raise FileNotFoundError(f"Missing source panel: {path}")
    img = Image.open(path).convert("RGBA")
    if remove_white:
        img = make_white_transparent(img)
    return trim_alpha(img, margin=margin)


def fit_box(img: Image.Image, max_width: int, max_height: int) -> Image.Image:
    img = img.convert("RGBA")
    ratio = min(max_width / img.width, max_height / img.height)
    size = (max(1, round(img.width * ratio)), max(1, round(img.height * ratio)))
    return img.resize(size, Image.Resampling.LANCZOS)


def fit_width(img: Image.Image, width: int) -> Image.Image:
    img = img.convert("RGBA")
    height = max(1, round(img.height * width / img.width))
    return img.resize((width, height), Image.Resampling.LANCZOS)


def paste_center(canvas: Image.Image, img: Image.Image, box: tuple[int, int, int, int]) -> None:
    x, y, w, h = box
    px = x + (w - img.width) // 2
    py = y + (h - img.height) // 2
    canvas.alpha_composite(img, (px, py))


def draw_arrow(draw: ImageDraw.ImageDraw, start: tuple[int, int], end: tuple[int, int]) -> None:
    draw.line([start, end], fill=BLACK, width=3)
    sx, sy = start
    ex, ey = end
    angle = math.atan2(ey - sy, ex - sx)
    head = 18
    left = (ex - head * math.cos(angle - math.pi / 6), ey - head * math.sin(angle - math.pi / 6))
    right = (ex - head * math.cos(angle + math.pi / 6), ey - head * math.sin(angle + math.pi / 6))
    draw.polygon([(ex, ey), left, right], fill=BLACK)


def draw_text_box(
    draw: ImageDraw.ImageDraw,
    xyxy: tuple[int, int, int, int],
    text: str,
    font: ImageFont.ImageFont,
    align: str = "center",
) -> None:
    draw.rectangle(xyxy, outline=BLACK, width=3)
    x1, y1, x2, y2 = xyxy
    lines = text.splitlines()
    line_heights = []
    line_widths = []
    for line in lines:
        bbox = draw.textbbox((0, 0), line, font=font)
        line_widths.append(bbox[2] - bbox[0])
        line_heights.append(bbox[3] - bbox[1])
    total_h = sum(line_heights) + (len(lines) - 1) * 8
    y = y1 + (y2 - y1 - total_h) // 2
    for line, line_w, line_h in zip(lines, line_widths, line_heights):
        if align == "left":
            x = x1 + 24
        else:
            x = x1 + (x2 - x1 - line_w) // 2
        draw.text((x, y), line, fill=BLACK, font=font)
        y += line_h + 8


def make_figure1(dest_dir: Path) -> Path:
    img = Image.new("RGBA", (2700, 1250), TRANSPARENT)
    draw = ImageDraw.Draw(img)
    font = load_font(44)
    small_font = load_font(38)

    box1 = (330, 110, 970, 230)
    box2 = (330, 430, 970, 580)
    box3 = (330, 885, 970, 1005)
    box4 = (1080, 540, 2440, 840)

    draw_text_box(draw, box1, "Data from MIMIC-IV\n(n = 76943)", font)
    draw_text_box(draw, box2, "Inclusion criteria: Sepsis 3.0\ndefinition(n=34677)", font)
    draw_text_box(draw, box3, "Patients Included(n=23872)", font)
    draw_text_box(
        draw,
        box4,
        "Patients who do not meet the criteria were excluded\nfollowing sequence\n\u2022  Age less than 18\n\u2022  Non-first ICU admission\n\u2022  No Access Records and Incomplete Data Records\n   n=10805",
        small_font,
        align="left",
    )

    draw_arrow(draw, ((box1[0] + box1[2]) // 2, box1[3]), ((box2[0] + box2[2]) // 2, box2[1]))
    draw_arrow(draw, ((box2[0] + box2[2]) // 2, box2[3]), ((box3[0] + box3[2]) // 2, box3[1]))
    mid_y = (box2[1] + box2[3]) // 2
    draw_arrow(draw, (box2[2], mid_y), (box4[0], mid_y))

    img = trim_alpha(img, margin=80)
    out = dest_dir / "Figure_1_final_transparent.png"
    img.save(out, optimize=True)
    return out


def make_figure2(source_dir: Path, dest_dir: Path) -> Path:
    panel = read_panel(source_dir, "Figure_1_3D_UMAP_paper.png", remove_white=True, margin=80)
    panel = fit_width(panel, 3000)
    canvas = Image.new("RGBA", (panel.width + 240, panel.height + 240), TRANSPARENT)
    canvas.alpha_composite(panel, (120, 120))
    out = dest_dir / "Figure_2_final_transparent.png"
    canvas.save(out, optimize=True)
    return out


def make_figure3(source_dir: Path, dest_dir: Path) -> Path:
    bar = read_panel(source_dir, "Figure_2A_Mortality_Bars.png", margin=30)
    km = read_panel(source_dir, "Figure_2BC_KM_Curves.png", margin=30)
    bar = fit_width(bar, 2800)
    km = fit_width(km, 3600)
    width = 3900
    gap = 120
    canvas = Image.new("RGBA", (width, 120 + bar.height + gap + km.height + 120), TRANSPARENT)
    canvas.alpha_composite(bar, ((width - bar.width) // 2, 120))
    canvas.alpha_composite(km, ((width - km.width) // 2, 120 + bar.height + gap))
    out = dest_dir / "Figure_3_final_transparent.png"
    canvas.save(out, optimize=True)
    return out


def make_figure4(source_dir: Path, dest_dir: Path) -> Path:
    heatmap = read_panel(source_dir, "Figure_3_SHAP_Heatmap.png", margin=80)
    out = dest_dir / "Figure_4_final_transparent.png"
    heatmap.save(out, optimize=True)
    return out


def make_figure5(source_dir: Path, dest_dir: Path) -> Path:
    names = [
        "Figure_4_Waterfall_Cluster_0.png",
        "Figure_4_Waterfall_Cluster_1.png",
        "Figure_4_Waterfall_Cluster_2.png",
        "Figure_4_Waterfall_Cluster_3.png",
    ]
    panels = [fit_box(read_panel(source_dir, name, margin=20), 2350, 1650) for name in names]
    cell_w, cell_h = 2350, 1650
    margin, gap = 120, 120
    canvas = Image.new("RGBA", (margin * 2 + cell_w * 2 + gap, margin * 2 + cell_h * 2 + gap), TRANSPARENT)
    for i, panel in enumerate(panels):
        x = margin + (i % 2) * (cell_w + gap)
        y = margin + (i // 2) * (cell_h + gap)
        paste_center(canvas, panel, (x, y, cell_w, cell_h))
    out = dest_dir / "Figure_5_final_transparent.png"
    canvas.save(out, optimize=True)
    return out


def make_figure6(source_dir: Path, dest_dir: Path) -> Path:
    roc_pr = fit_width(read_panel(source_dir, "Figure_5A_ROC_PR_Panel.png", margin=30), 3900)
    confusion = fit_width(read_panel(source_dir, "Figure_5B_Confusion_KS_Dist.png", margin=30), 4300)
    dca = read_panel(source_dir, "Figure_5C_DCA.png", margin=25)
    calibration = read_panel(source_dir, "Figure_5D_Calibration_Risk.png", margin=25)

    bottom_h = 1450
    dca = fit_box(dca, 1450, bottom_h)
    calibration = fit_box(calibration, 2850, bottom_h)

    width = 4600
    margin, gap = 120, 120
    height = margin * 2 + roc_pr.height + confusion.height + bottom_h + gap * 2
    canvas = Image.new("RGBA", (width, height), TRANSPARENT)
    y = margin
    canvas.alpha_composite(roc_pr, ((width - roc_pr.width) // 2, y))
    y += roc_pr.height + gap
    canvas.alpha_composite(confusion, ((width - confusion.width) // 2, y))
    y += confusion.height + gap
    canvas.alpha_composite(dca, (margin, y + (bottom_h - dca.height) // 2))
    canvas.alpha_composite(calibration, (width - margin - calibration.width, y + (bottom_h - calibration.height) // 2))

    out = dest_dir / "Figure_6_final_transparent.png"
    canvas.save(out, optimize=True)
    return out


def make_figure7(source_dir: Path, dest_dir: Path) -> Path:
    top_names = ["SHAP_Bar.png", "SHAP_Beeswarm.png", "SHAP_Decision.png"]
    bottom_names = ["Waterfall_Death.png", "Waterfall_Alive.png"]
    top_panels = [fit_box(read_panel(source_dir, name, margin=25), 1450, 1500) for name in top_names]
    bottom_panels = [fit_box(read_panel(source_dir, name, margin=25), 2200, 1450) for name in bottom_names]

    margin, gap = 120, 120
    width = 4800
    top_h = 1500
    bottom_h = 1450
    height = margin * 2 + top_h + bottom_h + gap
    canvas = Image.new("RGBA", (width, height), TRANSPARENT)

    cell_w = (width - margin * 2 - gap * 2) // 3
    for i, panel in enumerate(top_panels):
        x = margin + i * (cell_w + gap)
        paste_center(canvas, panel, (x, margin, cell_w, top_h))

    bottom_cell_w = (width - margin * 2 - gap) // 2
    y = margin + top_h + gap
    for i, panel in enumerate(bottom_panels):
        x = margin + i * (bottom_cell_w + gap)
        paste_center(canvas, panel, (x, y, bottom_cell_w, bottom_h))

    out = dest_dir / "Figure_7_final_transparent.png"
    canvas.save(out, optimize=True)
    return out


def make_contact_sheet(outputs: list[Path], out_path: Path, checker: bool = False) -> None:
    thumbs = []
    for path in outputs:
        img = Image.open(path).convert("RGBA")
        if checker:
            tile = 24
            bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
            draw = ImageDraw.Draw(bg)
            for y in range(0, img.height, tile):
                for x in range(0, img.width, tile):
                    if (x // tile + y // tile) % 2:
                        draw.rectangle((x, y, x + tile - 1, y + tile - 1), fill=(218, 218, 218, 255))
        else:
            bg = Image.new("RGBA", img.size, (255, 255, 255, 255))
        comp = Image.alpha_composite(bg, img).convert("RGB")
        thumb = ImageOps.contain(comp, (560, 380), method=Image.Resampling.LANCZOS)
        canvas = Image.new("RGB", (600, 450), "white")
        canvas.paste(thumb, ((600 - thumb.width) // 2, 40))
        ImageDraw.Draw(canvas).text((12, 10), f"{path.name}  {img.width}x{img.height}", fill="black")
        thumbs.append(canvas)

    cols = 2
    rows = math.ceil(len(thumbs) / cols)
    sheet = Image.new("RGB", (cols * 600, rows * 450), "#e8e8e8")
    for i, thumb in enumerate(thumbs):
        sheet.paste(thumb, ((i % cols) * 600, (i // cols) * 450))
    sheet.save(out_path, quality=92)


def build_all(source_dir: Path, dest_dir: Path, zip_path: Path) -> list[Path]:
    source_dir = source_dir.resolve()
    dest_dir.mkdir(parents=True, exist_ok=True)
    for pattern in ["Figure_*_final_transparent.png", "contact_sheet_*.png"]:
        for path in dest_dir.glob(pattern):
            path.unlink()

    outputs = [
        make_figure1(dest_dir),
        make_figure2(source_dir, dest_dir),
        make_figure3(source_dir, dest_dir),
        make_figure4(source_dir, dest_dir),
        make_figure5(source_dir, dest_dir),
        make_figure6(source_dir, dest_dir),
        make_figure7(source_dir, dest_dir),
    ]

    make_contact_sheet(outputs, dest_dir / "contact_sheet_on_white.png", checker=False)
    make_contact_sheet(outputs, dest_dir / "contact_sheet_checkerboard.png", checker=True)

    if zip_path.exists():
        zip_path.unlink()
    with zipfile.ZipFile(zip_path, "w", compression=zipfile.ZIP_DEFLATED) as archive:
        for path in outputs:
            archive.write(path, arcname=path.name)
    return outputs


def parse_args() -> argparse.Namespace:
    parser = argparse.ArgumentParser(description="Build final transparent manuscript figures.")
    parser.add_argument("--source-dir", type=Path, default=DEFAULT_SOURCE_DIR)
    parser.add_argument("--dest-dir", type=Path, default=DEFAULT_DEST_DIR)
    parser.add_argument("--zip-path", type=Path, default=DEFAULT_ZIP_PATH)
    return parser.parse_args()


def main() -> None:
    args = parse_args()
    outputs = build_all(args.source_dir, args.dest_dir, args.zip_path)
    for path in outputs:
        print(path)
    print(args.zip_path)


if __name__ == "__main__":
    main()
