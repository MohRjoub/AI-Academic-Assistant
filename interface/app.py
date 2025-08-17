"""Main UI for AI Academic Assistant (Gradio)."""
import base64
import os
import gradio as gr
from interface.tabs.home.home import get_home_tab
from interface.tabs.upload.upload import get_upload_tab
from interface.tabs.explain.explain import get_explain_tab
from interface.tabs.chat.chat import get_chat_tab
from interface.tabs.plan.plan import get_study_plan_tab
from interface.tabs.summarization.summarization import get_summarization_tab
from interface.tabs.generate_topics.topics import get_topics_tab
from interface.tabs.explain.constants import EXPLANATION_TREE


ICON_PATH = "interface/assets/homePage.png"
UPLOAD_PATH = "interface/assets/Upload.png"
CALENDAR_PATH = "interface/assets/Calender.png"
BRAIN_PATH = "interface/assets/Brain.png"


def encode_image_to_base64(path: str) -> str:
    """Return a base64 data URI (no prefix) for the given image path, or '' if missing."""
    if os.path.exists(path):
        with open(path, "rb") as fh:
            return base64.b64encode(fh.read()).decode("utf-8")
    return ""


ICON = encode_image_to_base64(ICON_PATH)
UPLOAD = encode_image_to_base64(UPLOAD_PATH)
CALENDAR = encode_image_to_base64(CALENDAR_PATH)
BRAIN = encode_image_to_base64(BRAIN_PATH)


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
    get_home_tab(ICON, UPLOAD, CALENDAR, BRAIN)
    get_upload_tab()
    get_explain_tab(EXPLANATION_TREE)
    get_chat_tab()
    get_study_plan_tab()
    get_summarization_tab()
    get_topics_tab()

demo.launch()
