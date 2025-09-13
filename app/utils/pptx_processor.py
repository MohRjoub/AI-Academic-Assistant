"""
Module: pptx_processor.py
Description: Converts PPTX files to PDF with minimal pages. 
Handles both text and images, stacking multiple slides per PDF page.
Extracts figures from PPTX or PDF into stored_figures/ as slide_<n>_fig_<m>.<ext>
"""

import os
import uuid
import shutil
from io import BytesIO
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from PIL import Image, UnidentifiedImageError
from pathlib import Path
from typing import Dict, List
import fitz


class PPTXProcessor:
    """
    Handles figure extraction and PPTX→PDF conversion.
    - Figures are saved under `figures_dir`
    - PDFs are saved under `outputs_dir`
    - Images are drawn from memory to avoid Windows file locks

    """

    def __init__(self, figures_dir="stored_figures", outputs_dir="outputs", slides_per_page=1):
        self.figures_dir = figures_dir
        self.outputs_dir = outputs_dir
        self.slides_per_page = slides_per_page
        os.makedirs(self.figures_dir, exist_ok=True)
        os.makedirs(self.outputs_dir, exist_ok=True)

    def convert_to_pdf_min_pages(self, pptx_path: str) -> str:
        """
        Render slide text and images into a compact PDF with `slides_per_page` slides per page.
        """
        prs = Presentation(pptx_path)
        uid = uuid.uuid4().hex[:8]
        pdf_path = os.path.join(self.outputs_dir, f"converted_min_{uid}.pdf")
        canv = canvas.Canvas(pdf_path, pagesize=A4)
        page_width, page_height = A4
        slide_count = 0
        text_y_start = page_height - 20

        for slide in prs.slides:
            slide_space = page_height / self.slides_per_page
            text_y = text_y_start - (slide_count %
                                     self.slides_per_page) * slide_space
            lines = [shape.text.strip() for shape in slide.shapes if hasattr(
                shape, "text") and shape.text.strip()]
            canv.setFont("Helvetica", 10)
            line_spacing = 12
            for line in lines:
                lower_bound = page_height - slide_space * \
                    ((slide_count % self.slides_per_page) + 1)
                if text_y - line_spacing < lower_bound:
                    break
                canv.drawString(40, text_y, line)
                text_y -= line_spacing
            for shape in slide.shapes:
                if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                    try:
                        buf = BytesIO(shape.image.blob)
                        with Image.open(buf) as im:
                            im.load()
                            w, h = im.size
                        buf.seek(0)
                        ir = ImageReader(buf)
                        max_w = page_width - 80
                        max_h = slide_space 
                        scale = min(max_w / w, max_h / h, 1)
                        new_w, new_h = w * scale, h * scale
                        canv.drawImage(ir, 40, text_y - new_h -
                                       10, width=new_w, height=new_h)
                        text_y -= new_h + 10
                    except (UnidentifiedImageError, OSError):
                        continue
            slide_count += 1
            if slide_count % self.slides_per_page == 0:
                canv.showPage()
        if slide_count % self.slides_per_page != 0:
            canv.showPage()
        canv.save()
        return pdf_path

    def clean_figures_dir(self) -> None:
        """Remove all previously stored figures before a new upload."""
        if not os.path.isdir(self.figures_dir):
            return
        for name in os.listdir(self.figures_dir):
            path = os.path.join(self.figures_dir, name)
            try:
                if os.path.isfile(path) or os.path.islink(path):
                    os.remove(path)
                elif os.path.isdir(path):
                    shutil.rmtree(path)
            except OSError:
                pass

    def _iter_picture_shapes(self, shapes):
        for shp in shapes:
            try:
                if shp.shape_type == MSO_SHAPE_TYPE.PICTURE:
                    yield shp
                elif shp.shape_type == MSO_SHAPE_TYPE.GROUP:
                    # search inside group
                    yield from self._iter_picture_shapes(shp.shapes)
                elif hasattr(shp, "image"):  # some placeholders expose .image
                    yield shp
            except Exception:
                continue

    def extract_and_store_figures_from_pptx(self, pptx_path: str) -> Dict[str, List[str]]:
        prs = Presentation(pptx_path)
        figure_map: Dict[str, List[str]] = {}

        for slide_index, slide in enumerate(prs.slides, start=1):
            slide_figures: List[str] = []
            pic_seq = 0
            # <— use the recursive iterator
            for shape in self._iter_picture_shapes(slide.shapes):
                try:
                    pic_seq += 1
                    img = shape.image
                    ext = (img.ext or "png").lower()
                    filename = f"slide_{slide_index}_fig_{pic_seq}.{ext}"
                    filepath = os.path.join(self.figures_dir, filename)
                    with open(filepath, "wb") as f:
                        f.write(img.blob)
                    slide_figures.append(filepath)
                except Exception:
                    continue

            if slide_figures:
                figure_map[f"Slide {slide_index}"] = slide_figures
        return figure_map
 # ---------- PDF: extract images ----------

    def extract_and_store_figures_from_pdf(self, pdf_path: str) -> Dict[str, List[str]]:
        """
        Extract page-embedded images from a PDF using PyMuPDF and store them as PNGs.
        Filenames follow slide_<page_index>_fig_<seq>.png for compatibility.
        Returns: Dict mapping "Slide N" (i.e., Page N) to list of image paths.
        """
        figure_map: Dict[str, List[str]] = {}
        doc = fitz.open(pdf_path)

        for page_idx in range(len(doc)):  # 0-based
            page = doc[page_idx]
            images = page.get_images(full=True)
            if not images:
                continue

            slide_index = page_idx + 1  # 1-based to match PPTX convention
            slide_figures: List[str] = []
            seq = 0

            for img in images:
                xref = img[0]
                try:
                    pix = fitz.Pixmap(doc, xref)
                    seq += 1
                    # Ensure RGB (convert CMYK/with alpha)
                    if pix.n >= 5:
                        pix = fitz.Pixmap(fitz.csRGB, pix)
                    filename = f"slide_{slide_index}_fig_{seq}.png"
                    filepath = os.path.join(self.figures_dir, filename)
                    pix.save(filepath)
                    slide_figures.append(
                        str(Path(filepath).resolve()).replace("\\", "/"))
                except Exception:
                    continue

            if slide_figures:
                figure_map[f"Slide {slide_index}"] = slide_figures

        doc.close()
        return figure_map

    def extract_images(self, path: str) -> Dict[str, List[str]]:
        """
        Detect file type (.pptx or .pdf) and extract images accordingly.
        """
        ext = Path(path).suffix.lower()
        if ext == ".pptx":
            return self.extract_and_store_figures_from_pptx(path)
        elif ext == ".pdf":
            return self.extract_and_store_figures_from_pdf(path)
        else:
            raise ValueError(
                "Only .pptx or .pdf are supported for image extraction.")

    # def extract_figures_from_pdf_by_di(self, pdf_path: str, di_doc: dict, dpi: int = 180) -> Dict[str, List[str]]:
    #     """
    #     Rasterize DI figure regions from a PDF (handles vector-only slides).
    #     Saves to stored_figures/slide_<page>_fig_<n>.png
    #     Returns {"Slide <page>": [paths...] }
    #     """
    #     os.makedirs(self.figures_dir, exist_ok=True)
    #     doc = fitz.open(pdf_path)
    #     out_map: Dict[str, List[str]] = {}
    #     per_page_count: Dict[int, int] = {}

    #     # Support both {"topics":{"topics":[...]}} and {"topics":[...]}
    #     topics = di_doc.get("topics") or {}
    #     if isinstance(topics, dict) and "topics" in topics:
    #         topics = topics["topics"]

    #     for t in topics or []:
    #         for fig in (t.get("figures") or []):
    #             brs = fig.get("boundingRegions") or []
    #             if not brs:
    #                 continue
    #             page_no = int(brs[0].get("pageNumber", 0) or 0)
    #             poly = brs[0].get("polygon") or []
    #             if page_no <= 0 or len(poly) < 8:
    #                 continue

    #             xs = poly[0::2]
    #             ys = poly[1::2]
    #             page = doc[page_no - 1]
    #             pw, ph = page.rect.width, page.rect.height

    #             # Heuristic for units:
    #             mx, my = max(xs), max(ys)
    #             if mx <= 1.0 and my <= 1.0:
    #                 # normalized [0..1]
    #                 x0, y0 = min(xs) * pw, min(ys) * ph
    #                 x1, y1 = max(xs) * pw, max(ys) * ph
    #             elif mx <= 25 and my <= 25:
    #                 # inches → points
    #                 x0, y0 = min(xs) * 72, min(ys) * 72
    #                 x1, y1 = max(xs) * 72, max(ys) * 72
    #             else:
    #                 # already in points
    #                 x0, y0, x1, y1 = min(xs), min(ys), max(xs), max(ys)

    #             rect = fitz.Rect(x0, y0, x1, y1)
    #             pm = page.get_pixmap(
    #                 matrix=fitz.Matrix(dpi/72, dpi/72), clip=rect)

    #             per_page_count[page_no] = per_page_count.get(page_no, 0) + 1
    #             seq = per_page_count[page_no]
    #             out = os.path.join(
    #                 self.figures_dir, f"slide_{page_no}_fig_{seq}.png")
    #             pm.save(out)

    #             out_map.setdefault(f"Slide {page_no}", []).append(
    #                 str(Path(out).resolve()).replace("\\", "/")
    #             )

    #     doc.close()
    #     return out_map

    def extract_and_store_figures(self, path: str):
        """
        Back-compat alias.
        Older code calls extract_and_store_figures(); we now route it to extract_images().
        """
        return self.extract_images(path)
processor = PPTXProcessor(slides_per_page=1)


def handle_upload(file):
    if not file:
        return None

    # Clean previously stored figures for every new upload
    processor.clean_figures_dir()

    # Extract figures (PPTX or PDF)
    try:
        processor.extract_images(file.name)
    except Exception as e:
        print("Figure extraction error:", e)

    # If PPTX → also build compact PDF; if PDF → return the same PDF path
    ext = Path(file.name).suffix.lower()
    try:
        if ext == ".pptx":
            return processor.convert_to_pdf_min_pages(file.name)
        elif ext == ".pdf":
            # Pass through original PDF so the output slot has something to download
            return file.name
        else:
            return None
    except Exception as e:
        print("Conversion error:", e)
        return None