"""PPTX utilities: extract figures and convert a PPTX to a compact PDF """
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
 
 
class PPTXProcessor:
    """
    Handles figure extraction and PPTX→PDF conversion.
    - Figures are saved under `figures_dir`
    - PDFs are saved under `outputs_dir`
    - Images are drawn from memory to avoid Windows file locks
 
    """
 
    def __init__(
        self,
        figures_dir: str = "stored_figures",
        outputs_dir: str = "outputs",
        slides_per_page: int = 2,
    ) -> None:
        """Initialize output directories and settings."""
        self.figures_dir = figures_dir
        self.outputs_dir = outputs_dir
        self.slides_per_page = slides_per_page
        os.makedirs(self.figures_dir, exist_ok=True)
        os.makedirs(self.outputs_dir, exist_ok=True)
 
    def convert_to_pdf_min_pages(self, pptx_path: str) -> str:
        """
        Render slide text and images into a compact PDF with `slides_per_page` slides per page.
 
        Args:
            pptx_path: Path to the PowerPoint file.
 
        Returns:
            Path to the generated PDF inside `outputs_dir`.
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
                        max_h = slide_space / 2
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
        if os.path.isdir(self.figures_dir):
            return
        for name in os.listdir(self.figures_dir):
            path = os.path.join(self.figures_dir, name)
            try:
                if os.path.isfile(path) or os.path.islink(path):
                    os.remove(path)
                elif os.path.isdir(path):
                    shutil.rmtree(path)
            except OSError:
                # Don't crash on a locked file; best-effort cleanup
                pass
 
    def extract_and_store_figures(self, pptx_path: str) -> dict:
        """
        Save each picture shape to disk and return a slide→paths map.
        Returns:
            Dict mapping "Slide N" to a list of extracted image file paths
        """
        prs = Presentation(pptx_path)
        figure_map: dict[str, list[str]] = {}
 
        for slide_index, slide in enumerate(prs.slides, start=1):
            slide_figures = []
            for shape_index, shape in enumerate(slide.shapes):
                if shape.shape_type == MSO_SHAPE_TYPE.PICTURE:
                    img = shape.image
                    filename = f"slide_{slide_index}_fig_{shape_index + 1}.{img.ext}"
                    filepath = os.path.join(self.figures_dir, filename)
                    with open(filepath, "wb") as f:
                        f.write(img.blob)
                    slide_figures.append(filepath)
            if slide_figures:
                figure_map[f"Slide {slide_index}"] = slide_figures
 
        return figure_map
 
 
processor = PPTXProcessor(slides_per_page=2)
 
 
def handle_upload(file):
    if not file:
        return None
 
    # Clean previously stored figures for every new upload
    processor.clean_figures_dir()
 
    # Extract figures (saved to disk) — optional, but requested
    try:
        processor.extract_and_store_figures(file.name)
    except Exception as e:
        # Keep going even if figure extraction fails; PDF conversion is still useful
        print("Figure extraction error:", e)
 
    # Convert to compact PDF
    try:
        return processor.convert_to_pdf_min_pages(file.name)
    except Exception as e:
        print("Conversion error:", e)
        return None
 
 