"""Main UI for AI Academic Assistant (Gradio)."""
import base64
import os
import gradio as gr
from interface.tabs.home.home import create_interface
from interface.tabs.about.about import about_section
from interface.tabs.navbar.navbar import create_navbar
from interface.tabs.footer.footer import create_footer
# Paths to your icon images
ICON_PATH = "interface/assets/homePage.png"
UPLOAD_PATH = "interface/assets/Upload.png"
EXTRACT_PATH = "interface/assets/Extract.png"
BRAIN_PATH = "interface/assets/Brain.png"

# Convert images to base64


def encode_image_to_base64(path: str) -> str:
    if os.path.exists(path):
        with open(path, "rb") as fh:
            return base64.b64encode(fh.read()).decode("utf-8")
    return ""


ICON = encode_image_to_base64(ICON_PATH)
UPLOAD = encode_image_to_base64(UPLOAD_PATH)
EXTRACT = encode_image_to_base64(EXTRACT_PATH)
BRAIN = encode_image_to_base64(BRAIN_PATH)

# Load CSS
style_path = os.path.join(os.path.dirname(__file__), "style.css")
with open(style_path, "r") as css_file:
    css = css_file.read()


with gr.Blocks(css=css) as demo:
    with gr.Column(visible=True, elem_id="landing-section") as landing:
        create_navbar(icon_b64=ICON)
        about_section()
        start_btn = gr.Button("Dive in", elem_id="start-btn")
        create_footer(icon_b64=ICON)

    with gr.Column(visible=False, elem_id="main-section") as main_area:
        create_navbar(icon_b64=ICON)
        create_interface(
            icon_b64=ICON,
            upload_b64=UPLOAD,
            extract_64=EXTRACT,
            brain_b64=BRAIN
        )
        create_footer(icon_b64=ICON)

    def start_app():
        return gr.update(visible=False), gr.update(visible=True)

    start_btn.click(
        start_app,
        inputs=[],
        outputs=[landing, main_area]
    )


demo.launch()
