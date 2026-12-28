"""Draw the invented CVs as PDFs and make scan-like copies of them."""
import io
import sys
from pathlib import Path

import numpy as np
import pymupdf
from PIL import Image, ImageFilter

W, H, M = 595, 842, 48
BOLD = {"helv": "hebo", "tiro": "tibo"}


def _column(page, text, x0, x1, y, font, colour):
    def put(s, x, y, size, f, c=colour):
        page.insert_text((x, y), s, fontsize=size, fontname="E" + f, color=c)

    for raw in text.strip("\n").split("\n"):
        size, f, indent, gap = 10.5, font, 0, 15
        if raw.startswith("# "):
            raw, size, f, gap = raw[2:], 22, BOLD[font], 26
        elif raw.startswith("## "):
            raw, size, f, gap = raw[3:], 13, BOLD[font], 19
            y += 9
        elif raw.startswith("- "):
            raw, indent = raw[2:], 12
            page.draw_circle((x0 + 4, y - 3.5), 1.6, color=colour, fill=colour)
        left, _, right = raw.partition(" >> ")
        if right:
            put(right, x1 - pymupdf.get_text_length(right, font, size), y, size, font)
            f = BOLD[font]
        line = ""
        for word in left.split(" "):
            if line and pymupdf.get_text_length(f"{line} {word}", f, size) > x1 - x0 - indent:
                put(line, x0 + indent, y, size, f)
                y, line = y + gap, word
            else:
                line = f"{line} {word}" if line else word
        put(line, x0 + indent, y, size, f)
        y += gap


def pdf_bytes(cv: dict) -> bytes:
    doc = pymupdf.open()
    page = doc.new_page(width=W, height=H)
    for f in (cv["font"], BOLD[cv["font"]]):  # embedded, so every character is available
        page.insert_font(fontname="E" + f, fontbuffer=pymupdf.Font(f).buffer)
    ink = (0.1, 0.1, 0.12)
    if side := cv.get("side"):
        dark = cv.get("dark")
        page.draw_rect((0, 0, 205, H), color=None, fill=(0.13, 0.2, 0.32) if dark else (0.92, 0.94, 0.96))
        _column(page, side, 22, 195, 70, cv["font"], (1, 1, 1) if dark else ink)
        _column(page, cv["main"], 228, W - 34, 70, cv["font"], ink)
    else:
        _column(page, cv["main"], M, W - M, 64, cv["font"], ink)
    return doc.tobytes()


def picture(pdf: bytes, dpi=300) -> Image.Image:
    with pymupdf.open(stream=pdf, filetype="pdf") as d:
        p = d[0].get_pixmap(dpi=dpi, colorspace=pymupdf.csGRAY)
        return Image.frombytes("L", (p.width, p.height), p.samples)


def _noise(img, sd, rng):
    return Image.fromarray(np.clip(np.asarray(img, float) + rng.normal(0, sd, (img.height, img.width)), 0, 255).astype("uint8"))


def _shade(img):
    a = np.asarray(img, float)
    xs, ys = np.linspace(0, 1, img.width), np.linspace(0, 1, img.height)[:, None]
    return Image.fromarray((a * (0.42 + 0.5 * (0.6 * xs + 0.4 * ys))).astype("uint8"))


def scan(pdf: bytes, kind: str, seed=0) -> bytes:
    """An image-only copy of the CV, like one from a scanner or phone."""
    rng = np.random.default_rng(seed)
    img = picture(pdf, 110 if kind == "low_res" else 300)
    if kind == "clean":
        img = _noise(img, 4, rng)
    elif kind == "low_res":
        img = _noise(img, 6, rng)
    elif kind == "skewed":
        img = _noise(img.rotate(3.5, resample=Image.BICUBIC, expand=True, fillcolor=255), 6, rng)
    elif kind == "noisy":
        img = _noise(img.filter(ImageFilter.GaussianBlur(1.2)), 45, rng)
    elif kind == "phone":
        img = _noise(_shade(img.rotate(-2, resample=Image.BICUBIC, expand=True, fillcolor=255)).filter(ImageFilter.GaussianBlur(1.5)), 10, rng)
    elif kind == "sideways":
        img = _noise(img.rotate(90, expand=True), 4, rng)
    else:
        raise ValueError(kind)
    buf = io.BytesIO()
    img.save(buf, "JPEG", quality=70)
    doc = pymupdf.open()
    page = doc.new_page(width=W if img.height > img.width else H, height=H if img.height > img.width else W)
    page.insert_image(page.rect, stream=buf.getvalue())
    return doc.tobytes()


KINDS = ["clean", "low_res", "skewed", "noisy", "phone", "sideways"]

if __name__ == "__main__":
    sys.path.insert(0, str(Path(__file__).parent))
    from cvs import DEV, FINAL, HOLDOUT
    out = Path(__file__).parent / "out"
    out.mkdir(exist_ok=True)
    for name, cv in {**DEV, **HOLDOUT, **FINAL}.items():
        pdf = pdf_bytes(cv)
        (out / f"{name}.pdf").write_bytes(pdf)
        (out / f"{name}_scan.pdf").write_bytes(scan(pdf, "phone"))
    print(f"Wrote {2 * len({**DEV, **HOLDOUT, **FINAL})} files to {out}")
