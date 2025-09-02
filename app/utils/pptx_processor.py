"""
Module: pptx_processor.py
Description: Converts PPTX files to PDF with minimal pages. 
Handles both text and images, stacking multiple slides per PDF page.
"""

import os
import uuid
from io import BytesIO
from pptx import Presentation
from pptx.enum.shapes import MSO_SHAPE_TYPE
from reportlab.pdfgen import canvas
from reportlab.lib.pagesizes import A4
from reportlab.lib.utils import ImageReader
from PIL import Image, UnidentifiedImageError

class PPTXProcessor:
    """Handle PPTX→PDF conversion."""
    def __init__(self, figures_dir="stored_figures", outputs_dir="outputs", slides_per_page=2):
        self.figures_dir = figures_dir
        self.outputs_dir = outputs_dir
        self.slides_per_page = slides_per_page
        os.makedirs(self.figures_dir, exist_ok=True)
        os.makedirs(self.outputs_dir, exist_ok=True)

    def convert_to_pdf_min_pages(self, pptx_path: str) -> str:
        prs = Presentation(pptx_path)
        uid = uuid.uuid4().hex[:8]
        pdf_path = os.path.join(self.outputs_dir, f"converted_min_{uid}.pdf")
        canv = canvas.Canvas(pdf_path, pagesize=A4)
        page_width, page_height = A4
        slide_count = 0
        text_y_start = page_height - 20

        for slide in prs.slides:
            slide_space = page_height / self.slides_per_page
            text_y = text_y_start - (slide_count % self.slides_per_page) * slide_space
            lines = [shape.text.strip() for shape in slide.shapes if hasattr(shape, "text") and shape.text.strip()]
            canv.setFont("Helvetica", 10)
            line_spacing = 12
            for line in lines:
                lower_bound = page_height - slide_space * ((slide_count % self.slides_per_page) + 1)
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
                        max_h = slide_space / 2
                        scale = min(max_w / w, max_h / h, 1)
                        new_w, new_h = w * scale, h * scale
                        canv.drawImage(ir, 40, text_y - new_h - 10, width=new_w, height=new_h)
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