# # import json
# # import re
# # import gradio as gr
# # from app.services.open_ai.openai import OpenAIClient

# # client = OpenAIClient()

# # # ----------------------------
# # # Constants
# # # ----------------------------
# # MAX_FORMULAS = 10
# # MAX_PARAGRAPH_LENGTH = 1000  # characters

# # # ----------------------------
# # # Formula Cleaning
# # # ----------------------------
# # def clean_formula(latex_str: str) -> str:
# #     """
# #     Clean OCR-style LaTeX formulas for proper display.
# #     Converts \mathrm { e p o c h } -> \mathrm{epoch} etc.
# #     """
# #     latex_str = re.sub(r"\\([a-zA-Z]+)\s*\{\s*([^\{\}]+?)\s*\}", r"\\\1{\2}", latex_str)
# #     latex_str = re.sub(r"\s+", " ", latex_str)
# #     return latex_str.strip()

# # # ----------------------------
# # # Trim topic to avoid context length issues
# # # ----------------------------
# # def trim_topic_for_ai(topic_json: dict) -> dict:
# #     formulas = topic_json.get("formulas", [])[:MAX_FORMULAS]

# #     paragraph = topic_json.get("paragraph", "")
# #     if len(paragraph) > MAX_PARAGRAPH_LENGTH:
# #         paragraph = paragraph[:MAX_PARAGRAPH_LENGTH] + " ..."

# #     return {
# #         "content": topic_json.get("content", ""),
# #         "paragraph": paragraph,
# #         "formulas": formulas
# #     }

# # # ----------------------------
# # # Explain Topic with AI
# # # ----------------------------
# # def explain_topic_with_ai(topic_json, system_prompt, user_prompt, assistant_prompt=None, save_to_file=None, temperature=0.85):
# #     # Trim topic to reduce token usage
# #     topic_json = trim_topic_for_ai(topic_json)

# #     # Clean and prepare formulas for AI
# #     cleaned_formulas = []
# #     for f in topic_json.get("formulas", []):
# #         if "value" in f:
# #             val = clean_formula(f["value"])
# #             # Wrap all formulas inline for embedding
# #             cleaned_formulas.append(f"$ {val} $")
# #     topic_json["formulas"] = cleaned_formulas

# #     user_content = f"{user_prompt}\n\n{json.dumps(topic_json, ensure_ascii=False, indent=2)}"

# #     messages = [
# #         {"role": "system", "content": system_prompt},
# #         {"role": "user", "content": user_content}
# #     ]
# #     if assistant_prompt:
# #         messages.append({"role": "assistant", "content": assistant_prompt})

# #     explanation = client.chat(messages, temperature=temperature)

# #     if save_to_file:
# #         with open(save_to_file, "w", encoding="utf-8") as f:
# #             f.write(explanation)

# #     return explanation

# # # ----------------------------
# # # Gradio UI
# # # ----------------------------
# # def launch_explainer_ui():
# #     with gr.Blocks(title="🌟 Creative Topic Explainer") as demo:
# #         gr.Markdown("## Welcome to the **Creative AI Mentor**!")
# #         gr.Markdown(
# #             "Upload your topics JSON, select a topic, and get a **story-like explanation** "
# #             "with formulas embedded and figures referenced creatively!"
# #         )

# #         file_input = gr.File(label="Upload topics JSON", file_types=[".json"])
# #         topic_dropdown = gr.Dropdown(choices=[], label="Select Topic")
# #         explanation_md = gr.Markdown("", label="AI Mentor Explanation", elem_classes=["markdown"])
# #         image_gallery = gr.Gallery(label="Figures and Visuals", columns=3, height=300)
# #         state = gr.State({"topics": [], "labels": []})

# #         # --- File Upload ---
# #         def on_upload(file):
# #             if not file:
# #                 return gr.update(choices=[]), "", [], {"topics": [], "labels": []}
# #             try:
# #                 with open(file.name, "r", encoding="utf-8") as f:
# #                     data = json.load(f)

# #                 if isinstance(data, dict) and "topics" in data and "topics" in data["topics"]:
# #                     topics = data["topics"]["topics"]
# #                 elif isinstance(data, list):
# #                     topics = data
# #                 else:
# #                     return gr.update(choices=[]), "Invalid JSON format: nested 'topics' not found.", [], {"topics": [], "labels": []}

# #                 labels = []
# #                 for i, t in enumerate(topics):
# #                     if isinstance(t, dict):
# #                         labels.append(t.get("content") or f"Topic {i+1}")
# #                     else:
# #                         labels.append(str(t))

# #                 return gr.update(choices=labels, value=labels[0] if labels else None), "", [], {"topics": topics, "labels": labels}

# #             except Exception as e:
# #                 return gr.update(choices=[]), f"Error loading file: {e}", [], {"topics": [], "labels": []}

# #         # --- Topic Selection ---
# #         def on_select(label, state):
# #             topics = state.get("topics", [])
# #             labels = state.get("labels", [])
# #             if not topics:
# #                 return "No topic selected.", []

# #             idx = labels.index(label)
# #             topic = topics[idx]

# #             if isinstance(topic, dict):
# #                 input_json = {
# #                     "content": topic.get("content", ""),
# #                     "paragraph": topic.get("paragraph", ""),
# #                     "formulas": topic.get("formulas", []),
# #                     "figures": topic.get("figures", [])
# #                 }
# #             else:
# #                 input_json = {"content": str(topic), "paragraph": "", "formulas": [], "figures": []}

# #             system_prompt = (
# #                 "You are a **Creative AI Mentor**.\n"
# #                 "Explain topics creatively in a story-like way.\n"
# #                 "Embed all provided formulas inside the explanation using proper LaTeX syntax ($...$ for inline, $$...$$ for display).\n"
# #                 "Reference figures playfully where appropriate.\n"
# #                 "Organize content into: Introduction, Detailed Explanation, Summary.\n"
# #                 "Provide mini-challenges or tips if possible.\n"
# #                 "Make the explanation visually clear and engaging."
# #             )
# #             user_prompt = "Please explain the following topic with its formulas embedded inside the text:"

# #             explanation = explain_topic_with_ai(
# #                 input_json,
# #                 system_prompt,
# #                 user_prompt,
# #                 save_to_file=f"{input_json.get('content','topic')}.txt"
# #             )

# #             # Figures
# #             imgs = []
# #             if isinstance(topic, dict):
# #                 imgs = [
# #                     (f.get("stored_path"), f.get("caption") or f.get("figure_id"))
# #                     for f in topic.get("figures", []) if isinstance(f, dict) and f.get("stored_path")
# #                 ]

# #             return explanation, imgs

# #         # --- Event bindings ---
# #         file_input.change(on_upload, inputs=file_input, outputs=[topic_dropdown, explanation_md, image_gallery, state])
# #         topic_dropdown.change(on_select, inputs=[topic_dropdown, state], outputs=[explanation_md, image_gallery])

# #     demo.launch()


# # if __name__ == "__main__":
# #     launch_explainer_ui()

# # from app.services.open_ai.openai import OpenAIClient
# import json
# import re
# import gradio as gr
# from app.services.open_ai.openai import OpenAIClient
# client = OpenAIClient()

# # ----------------------------
# # Constants
# # ----------------------------
# MAX_FORMULAS = 10
# MAX_PARAGRAPH_LENGTH = 2000  # characters

# # ----------------------------
# # Clean OCR LaTeX formulas
# # ----------------------------
# def clean_formula(latex_str: str) -> str:
#     """
#     Clean OCR-style LaTeX formulas:
#     - Remove extra spaces in commands like \mathrm { p r o m p t } -> \mathrm{prompt}
#     - Keep proper LaTeX subscripts and braces
#     """
#     # Remove spaces inside LaTeX commands
#     latex_str = re.sub(
#         r'\\([a-zA-Z]+)\s*\{\s*([^\{\}]+?)\s*\}',
#         lambda m: f"\\{m.group(1)}{{{m.group(2).replace(' ','')}}}",
#         latex_str
#     )
#     # Remove spaces between letters outside commands
#     latex_str = re.sub(r'([a-zA-Z])\s+', r'\1', latex_str)
#     # Remove multiple spaces
#     latex_str = re.sub(r'\s+', ' ', latex_str)
#     return latex_str.strip()

# # ----------------------------
# # Trim topic to avoid token limit
# # ----------------------------
# def trim_topic_for_ai(topic_json: dict) -> dict:
#     formulas = topic_json.get("formulas", [])[:MAX_FORMULAS]
#     paragraph = topic_json.get("paragraph", "")
#     if len(paragraph) > MAX_PARAGRAPH_LENGTH:
#         paragraph = paragraph[:MAX_PARAGRAPH_LENGTH] + " ..."
#     return {
#         "content": topic_json.get("content", ""),
#         "paragraph": paragraph,
#         "formulas": formulas,
#         "figures": topic_json.get("figures", [])
#     }

# # ----------------------------
# # Explain Topic with AI
# # ----------------------------
# def explain_topic_with_ai(topic_json, temperature=0.85, save_to_file=None):
#     topic_json = trim_topic_for_ai(topic_json)

#     # Clean formulas and wrap in LaTeX
#     cleaned_formulas = []
#     for f in topic_json.get("formulas", []):
#         if "value" in f:
#             val = clean_formula(f["value"])
#             kind = f.get("kind", "inline")
#             if kind == "inline":
#                 cleaned_formulas.append(f"${val}$")
#             else:
#                 cleaned_formulas.append(f"$$ {val} $$")
#     topic_json["formulas"] = cleaned_formulas

#     # ---------------- Prompt ----------------
#     system_prompt = (
#         "You are a **Creative AI Mentor**. "
#         "Explain technical topics in a **fun, story-like, engaging, and visual way**. "
#         "Embed formulas naturally inside the text using $...$ for inline and $$...$$ for display. "
#         "Reference figures creatively. "
#         "Organize content into **Introduction, Detailed Explanation, Summary**, "
#         "and provide mini-challenges or tips. "
#         "Use metaphors, analogies, and humor to make it memorable."
#     )

#     user_prompt = (
#         "Explain the following topic to a curious learner, embedding all formulas inside paragraphs. "
#         "Do NOT list formulas at the end. Make it clear, visual, and creative.\n\n"
#         f"Topic JSON:\n{json.dumps(topic_json, ensure_ascii=False, indent=2)}"
#     )

#     messages = [
#         {"role": "system", "content": system_prompt},
#         {"role": "user", "content": user_prompt}
#     ]

#     explanation = client.chat(messages, temperature=temperature)

#     if save_to_file:
#         with open(save_to_file, "w", encoding="utf-8") as f:
#             f.write(explanation)

#     return explanation

# # ----------------------------
# # Gradio UI
# # ----------------------------
# def launch_explainer_ui():
#     with gr.Blocks(title="🌟 Creative Topic Explainer") as demo:
#         gr.Markdown("## Welcome to the **Creative AI Mentor**!")
#         gr.Markdown(
#             "Upload your topics JSON, select a topic, and get a **story-like explanation** "
#             "with formulas embedded and figures referenced creatively!"
#         )

#         file_input = gr.File(label="Upload topics JSON", file_types=[".json"])
#         topic_dropdown = gr.Dropdown(choices=[], label="Select Topic")
#         explanation_md = gr.Markdown("", label="AI Mentor Explanation", elem_classes=["markdown"])
#         image_gallery = gr.Gallery(label="Figures and Visuals", columns=3, height=300)
#         state = gr.State({"topics": [], "labels": []})

#         # --- File Upload ---
#         def on_upload(file):
#             if not file:
#                 return gr.update(choices=[]), "", [], {"topics": [], "labels": []}
#             try:
#                 with open(file.name, "r", encoding="utf-8") as f:
#                     data = json.load(f)

#                 # Support both {"topics": {"topics": [...]}} or a list
#                 if isinstance(data, dict) and "topics" in data and "topics" in data["topics"]:
#                     topics = data["topics"]["topics"]
#                 elif isinstance(data, list):
#                     topics = data
#                 else:
#                     return gr.update(choices=[]), "Invalid JSON format.", [], {"topics": [], "labels": []}

#                 labels = [t.get("content") if isinstance(t, dict) else str(t) for t in topics]

#                 return gr.update(choices=labels, value=labels[0] if labels else None), "", [], {"topics": topics, "labels": labels}

#             except Exception as e:
#                 return gr.update(choices=[]), f"Error loading file: {e}", [], {"topics": [], "labels": []}

#         # --- Topic Selection ---
#         def on_select(label, state):
#             topics = state.get("topics", [])
#             labels = state.get("labels", [])
#             if not topics:
#                 return "No topic selected.", []

#             idx = labels.index(label)
#             topic = topics[idx]

#             if isinstance(topic, dict):
#                 input_json = {
#                     "content": topic.get("content", ""),
#                     "paragraph": topic.get("paragraph", ""),
#                     "formulas": topic.get("formulas", []),
#                     "figures": topic.get("figures", [])
#                 }
#             else:
#                 input_json = {"content": str(topic), "paragraph": "", "formulas": [], "figures": []}

#             explanation = explain_topic_with_ai(input_json, save_to_file=f"{input_json.get('content','topic')}.txt")

#             # Figures
#             imgs = []
#             if isinstance(topic, dict):
#                 imgs = [
#                     (f.get("stored_path"), f.get("caption") or f.get("figure_id"))
#                     for f in topic.get("figures", []) if isinstance(f, dict) and f.get("stored_path")
#                 ]

#             return explanation, imgs

#         # --- Event bindings ---
#         file_input.change(on_upload, inputs=file_input, outputs=[topic_dropdown, explanation_md, image_gallery, state])
#         topic_dropdown.change(on_select, inputs=[topic_dropdown, state], outputs=[explanation_md, image_gallery])

#     demo.launch()


# if __name__ == "__main__":
#     launch_explainer_ui()
import json
import re
import gradio as gr
import markdown  # pip install markdown
from app.services.open_ai.openai import OpenAIClient
import uuid

client = OpenAIClient()

# ----------------------------
# Constants
# ----------------------------
MAX_FORMULAS = 10
MAX_PARAGRAPH_LENGTH = 2000

# ----------------------------
# Clean OCR LaTeX formulas
# ----------------------------
def clean_formula(latex_str: str) -> str:
    latex_str = re.sub(
        r'\\([a-zA-Z]+)\s*\{\s*([^\{\}]+?)\s*\}',
        lambda m: f"\\{m.group(1)}{{{m.group(2).replace(' ','')}}}",
        latex_str
    )
    latex_str = re.sub(r'([a-zA-Z])\s+', r'\1', latex_str)
    latex_str = re.sub(r'\s+', ' ', latex_str)
    return latex_str.strip()

# ----------------------------
# Trim topic for AI
# ----------------------------
def trim_topic_for_ai(topic_json: dict) -> dict:
    formulas = topic_json.get("formulas", [])[:MAX_FORMULAS]
    paragraph = topic_json.get("paragraph", "")
    if len(paragraph) > MAX_PARAGRAPH_LENGTH:
        paragraph = paragraph[:MAX_PARAGRAPH_LENGTH] + " ..."
    return {
        "content": topic_json.get("content", ""),
        "paragraph": paragraph,
        "formulas": formulas,
        "figures": topic_json.get("figures", [])
    }

# ----------------------------
# Fix LaTeX rendering
# ----------------------------
def fix_latex_rendering(text):
    text = re.sub(r'\(\s*\$(.+?)\$\s*\)', r'$\1$', text)
    text = re.sub(r'\\\(\s*(.+?)\s*\\\)', r'$\1$', text)
    return text

# ----------------------------
# Convert Markdown -> HTML + MathJax
# ----------------------------
def markdown_to_html(md_text: str) -> str:
    container_id = f"mathjax-{uuid.uuid4().hex}"
    html_content = markdown.markdown(md_text, extensions=['fenced_code', 'tables'])
    mathjax_html = f"""
    <div id="{container_id}">
        {html_content}
    </div>
    <script type="text/javascript" async
        src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js">
    </script>
    <script type="text/javascript">
        MathJax.typesetPromise([document.getElementById('{container_id}')]).catch(console.error);
    </script>
    <style>
        body {{font-family: Arial, sans-serif; line-height: 1.6; font-size: 16px;}}
        p {{margin-bottom: 1em;}}
        h1, h2, h3, h4 {{margin-top: 1em; margin-bottom: 0.5em;}}
        ul, ol {{margin-left: 1.5em; margin-bottom: 1em;}}
        .mjx-chtml {{font-size: 1.5em !important; line-height: 1.5 !important;}}
        .MathJax_Display {{margin: 1em 0; font-size: 1.6em !important;}}
    </style>
    """
    return mathjax_html

# ----------------------------
# Explain topic using AI
# ----------------------------
def explain_topic_with_ai(topic_json, temperature=0.85, save_to_file=None):
    topic_json = trim_topic_for_ai(topic_json)

    # Clean formulas
    cleaned_formulas = []
    for f in topic_json.get("formulas", []):
        if "value" in f:
            val = clean_formula(f["value"])
            kind = f.get("kind", "inline")
            if kind == "inline":
                cleaned_formulas.append(f"${val}$")
            else:
                cleaned_formulas.append(f"$$ {val} $$")
    topic_json["formulas"] = cleaned_formulas

    system_prompt = (
        "You are a **Creative AI Mentor**. Explain topics in Markdown with headings, bold, lists, etc. "
        "Embed LaTeX formulas using $...$ (inline) and $$...$$ (display). "
        "Organize content into Introduction, Detailed Explanation, Summary. "
        "Make formulas clear and readable for display. Include mini-challenges or tips."
    )

    user_prompt = (
        "Explain the following topic to a curious learner using Markdown. "
        "Do not break Markdown. Embed formulas properly.\n\n"
        f"Topic JSON:\n{json.dumps(topic_json, ensure_ascii=False, indent=2)}"
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    explanation_md = client.chat(messages, temperature=temperature)
    explanation_md = fix_latex_rendering(explanation_md)

    if save_to_file:
        safe_filename = re.sub(r'[^\w\-_\. ]', '_', topic_json.get("content","topic"))
        with open(f"{safe_filename}.md", "w", encoding="utf-8") as f:
            f.write(explanation_md)

    explanation_html = markdown_to_html(explanation_md)
    return explanation_html

# ----------------------------
# Gradio UI
# ----------------------------
def launch_explainer_ui():
    with gr.Blocks(title="🌟 Creative Topic Explainer") as demo:
        gr.Markdown("## Welcome to the **Creative AI Mentor**!")
        gr.Markdown(
            "Upload your topics JSON, select a topic, and get a **story-like explanation** "
            "with formulas embedded and rendered clearly!"
        )

        file_input = gr.File(label="Upload topics JSON", file_types=[".json"])
        topic_dropdown = gr.Dropdown(choices=[], label="Select Topic")
        explanation_html = gr.HTML("", label="AI Mentor Explanation")
        image_gallery = gr.Gallery(label="Figures and Visuals", columns=3, height=300)
        state = gr.State({"topics": [], "labels": []})

        # --- File upload handler ---
        def on_upload(file):
            if not file:
                return gr.update(choices=[]), "", [], {"topics": [], "labels": []}
            try:
                with open(file.name, "r", encoding="utf-8") as f:
                    data = json.load(f)

                if isinstance(data, dict) and "topics" in data and "topics" in data["topics"]:
                    topics = data["topics"]["topics"]
                elif isinstance(data, list):
                    topics = data
                else:
                    return gr.update(choices=[]), "Invalid JSON format.", [], {"topics": [], "labels": []}

                labels = [t.get("content") if isinstance(t, dict) else str(t) for t in topics]

                return gr.update(choices=labels, value=labels[0] if labels else None), "", [], {"topics": topics, "labels": labels}

            except Exception as e:
                return gr.update(choices=[]), f"Error loading file: {e}", [], {"topics": [], "labels": []}

        # --- Topic selection handler ---
        def on_select(label, state):
            topics = state.get("topics", [])
            labels = state.get("labels", [])
            if not topics:
                return "No topic selected.", []

            idx = labels.index(label)
            topic = topics[idx]

            if isinstance(topic, dict):
                input_json = {
                    "content": topic.get("content", ""),
                    "paragraph": topic.get("paragraph", ""),
                    "formulas": topic.get("formulas", []),
                    "figures": topic.get("figures", [])
                }
            else:
                input_json = {"content": str(topic), "paragraph": "", "formulas": [], "figures": []}

            explanation_content = explain_topic_with_ai(input_json, save_to_file=f"{input_json.get('content','topic')}.md")

            imgs = []
            if isinstance(topic, dict):
                imgs = [
                    (f.get("stored_path"), f.get("caption") or f.get("figure_id"))
                    for f in topic.get("figures", []) if isinstance(f, dict) and f.get("stored_path")
                ]

            return explanation_content, imgs

        file_input.change(on_upload, inputs=file_input, outputs=[topic_dropdown, explanation_html, image_gallery, state])
        topic_dropdown.change(on_select, inputs=[topic_dropdown, state], outputs=[explanation_html, image_gallery])

    demo.launch()

if __name__ == "__main__":
    launch_explainer_ui()
