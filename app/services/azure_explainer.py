import os
import json
import gradio as gr
from openai import AzureOpenAI
from dotenv import load_dotenv
from app.utils.fig_map import topic_explanation_with_images

# Load environment variables from .env
load_dotenv()

def explain_with_openai(input_json: dict) -> str:
    endpoint = os.getenv("OPENAIENDPOINT_URL")
    deployment = os.getenv("DEPLOYMENT_NAME", "gpt-35-turbo")
    api_key = os.getenv("AZURE_OPENAI_API_KEY")

    client = AzureOpenAI(
        azure_endpoint=endpoint,
        api_key=api_key,
        api_version="2025-01-01-preview",
    )

    system_prompt = (
        "You are an expert AI teaching assistant. Your task is to provide comprehensive, structured, and clear explanations for technical topics using the input data provided in JSON format. "
        "Your explanation should be detailed, learner-friendly, and integrate all formulas and figures naturally.\n\n"
        "Input JSON format:\n"
        "{\n"
        '  "content": "<Topic title or subtopic>",\n'
        '  "paragraph": "<Detailed paragraph text>",\n'
        '  "formulas": [...],\n'
        '  "figures": [...]\n'
        "}\n\n"
        "Instructions:\n"
        "1. Read the topic from `content` and paragraph from `paragraph`.\n"
        "2. Integrate each formula from `formulas` naturally using LaTeX.\n"
        "3. Reference each figure from `figures`.\n"
        "4. Organize output in three sections: Introduction, Detailed Explanation, Summary.\n"
        "5. Use clear, educational language.\n"
        "6. Rephrase paragraph content; do not copy verbatim.\n"
        "7. If formulas or figures are missing, mention politely and continue.\n\n"
        "Output format:\n"
        "- Structured text with headings\n"
        "- Inline LaTeX formulas\n"
        "- Figures referenced properly"
    )

    user_content = json.dumps(input_json, ensure_ascii=False, indent=2)

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_content}
    ]

    completion = client.chat.completions.create(
        model=deployment,
        messages=messages,
        max_tokens=1600,
        temperature=0.7,
        top_p=0.95,
        frequency_penalty=0,
        presence_penalty=0,
        stop=None,
        stream=False
    )

    return completion.choices[0].message.content

# --- Gradio UI for topic selection and explanation with images ---
def launch_topic_explainer_ui(topics_json: dict):
    topics = topics_json.get("topics", [])
    topic_labels = [t.get("title") or t.get("content") or f"Topic {i+1}" for i, t in enumerate(topics)]

    def explain_selected_topic(idx):
        topic = topics[idx]
        input_json = {
            "content": topic.get("title") or topic.get("content"),
            "paragraph": topic.get("description") or topic.get("paragraph"),
            "formulas": topic.get("formulas", []),
            "figures": [
                {"caption": f.get("caption"), "figure_id": f.get("figure_id")} for f in topic.get("resolved_figures", [])
            ]
        }
        explanation = explain_with_openai(input_json)
        return topic_explanation_with_images(topic, explanation)

    with gr.Blocks(title="Topic Explainer with Images") as demo:
        gr.Markdown("## Select a topic to see its explanation and images")
        dd = gr.Dropdown(choices=topic_labels, label="Topic", value=topic_labels[0] if topic_labels else None)
        html_out = gr.HTML("", label="Explanation and Images")
        def on_select(label):
            idx = topic_labels.index(label)
            return explain_selected_topic(idx)
        dd.change(on_select, inputs=dd, outputs=html_out)
        # Show first topic by default
        if topic_labels:
            html_out.value = explain_selected_topic(0)
    demo.launch()

def launch_topic_explainer_ui_with_upload():
    with gr.Blocks(title="Topic Explainer with Images") as demo:
        gr.Markdown("## Upload a topics JSON file, then select a topic to see its explanation and images")
        file_input = gr.File(label="Upload topics_with_figs.json", file_types=[".json"])
        dd = gr.Dropdown(choices=[], label="Topic")
        md_out = gr.Markdown("", label="Explanation")
        img_gallery = gr.Gallery(label="Related Images", columns=3, height=320)
        state = gr.State({"topics": [], "labels": []})

        def on_upload(file):
            if not file:
                return gr.update(choices=[]), "", [], {"topics": [], "labels": []}
            try:
                file_path = getattr(file, 'name', file)
                if hasattr(file, 'read') and not isinstance(file, str):
                    file.seek(0)
                    topics_json = json.load(file)
                else:
                    with open(file_path, "r", encoding="utf-8") as f:
                        topics_json = json.load(f)
                if isinstance(topics_json.get("topics"), dict) and "topics" in topics_json["topics"]:
                    topics = topics_json["topics"]["topics"]
                else:
                    topics = topics_json.get("topics", [])
                # Sort topics by slide/figure if possible
                def topic_sort_key(t):
                    figs = t.get("resolved_figures", [])
                    if figs:
                        f = figs[0]
                        return (f.get("slide_index", 0), f.get("seq_on_slide", 0))
                    return (0, 0)
                topics = sorted(topics, key=topic_sort_key)
                # Add slide number to label for clarity
                def label_with_slide(t, i):
                    figs = t.get("resolved_figures", [])
                    if figs:
                        slide = figs[0].get("slide_index", 0)
                        return f"Slide {slide}: " + (t.get("title") or t.get("content") or f"Topic {i+1}")
                    return t.get("title") or t.get("content") or f"Topic {i+1}"
                labels = [label_with_slide(t, i) for i, t in enumerate(topics)]
                choices = labels
                value = labels[0] if labels else None
                md, imgs = explain_selected_topic_with_state(0, topics, return_imgs=True)
                return gr.update(choices=choices, value=value), md, imgs, {"topics": topics, "labels": labels}
            except Exception as e:
                return gr.update(choices=[]), f"Error loading file: {e}", [], {"topics": [], "labels": []}

        def explain_selected_topic_with_state(idx, topics, return_imgs=False):
            if not topics or idx >= len(topics):
                return ("No topic selected.", []) if return_imgs else "No topic selected."
            topic = topics[idx]
            input_json = {
                "content": topic.get("title") or topic.get("content"),
                "paragraph": topic.get("description") or topic.get("paragraph"),
                "formulas": topic.get("formulas", []),
                "figures": [
                    {"caption": f.get("caption"), "figure_id": f.get("figure_id")} for f in topic.get("resolved_figures", [])
                ]
            }
            explanation = explain_with_openai(input_json)
            imgs = []
            # Only show images for the same slide as the topic's first resolved figure
            figs = topic.get("resolved_figures", [])
            slide = figs[0].get("slide_index") if figs else None
            filtered_figs = [f for f in figs if f.get("slide_index") == slide] if slide is not None else figs
            sorted_figs = sorted(filtered_figs, key=lambda f: f.get("seq_on_slide", 0))
            for fig in sorted_figs:
                img_path = fig.get("stored_path")
                caption = fig.get("caption") or fig.get("figure_id")
                if img_path:
                    imgs.append((f"file://{img_path}", caption))
            return (explanation, imgs) if return_imgs else explanation

        def on_select(label, state):
            topics = state.get("topics", [])
            labels = state.get("labels", [])
            if not topics or not labels:
                return "No topic selected.", []
            try:
                idx = labels.index(label)
            except Exception:
                idx = 0
            return explain_selected_topic_with_state(idx, topics, return_imgs=True)

        file_input.change(on_upload, inputs=file_input, outputs=[dd, md_out, img_gallery, state])
        dd.change(on_select, inputs=[dd, state], outputs=[md_out, img_gallery])
    demo.launch()

if __name__ == "__main__":
    launch_topic_explainer_ui_with_upload()
