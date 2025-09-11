"""Main UI for AI Academic Assistant (Gradio)."""
import base64
import os
import gradio as gr
from interface.tabs.home.home import create_interface

# Paths to your icon images
ICON_PATH = "interface/assets/homePage.png"
UPLOAD_PATH = "interface/assets/Upload.png"
CALENDAR_PATH = "interface/assets/Calender.png"
BRAIN_PATH = "interface/assets/Brain.png"

# Convert images to base64
def encode_image_to_base64(path: str) -> str:
    if os.path.exists(path):
        with open(path, "rb") as fh:
            return base64.b64encode(fh.read()).decode("utf-8")
    return ""

ICON = encode_image_to_base64(ICON_PATH)
UPLOAD = encode_image_to_base64(UPLOAD_PATH)
CALENDAR = encode_image_to_base64(CALENDAR_PATH)
BRAIN = encode_image_to_base64(BRAIN_PATH)

# Load CSS
style_path = os.path.join(os.path.dirname(__file__), "style.css")
with open(style_path, "r") as css_file:
    css = css_file.read()

# Launch Gradio app
with gr.Blocks(css=css) as demo:
    create_interface(
        icon_b64=ICON,
        upload_b64=UPLOAD,
        calendar_b64=CALENDAR,
        brain_b64=BRAIN
    )

# port = int(os.getenv("PORT", 7860))
# demo.launch(server_name="0.0.0.0", server_port=port)
demo.launch()