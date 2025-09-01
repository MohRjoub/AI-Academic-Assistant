"""Main UI for AI Academic Assistant (Gradio)."""
import os
import gradio as gr
from tabs.upload.upload import create_interface

style_path = os.path.join(os.path.dirname(__file__), "style.css")
with open(style_path, "r") as css_file:
    css = css_file.read()

def handle_upload(files: list[gr.File] | None) -> str:
    """Return a friendly listing of uploaded files."""
    if not files:
        return "No files uploaded."
    names = [f.name for f in files]
    return "Uploaded files:\n" + "\n".join(names)

with gr.Blocks(css=css) as demo:
    create_interface()
   

demo.launch()
