# interface/tabs/generate_topics/three_pane.py
import gradio as gr
from app.core.explainer import TopicExplainer
import json

def render_three_pane_section():
    """
    Returns: (root, topics_radio, summary_btn, explain_btn, expl_md,
    figs_gallery, new_file_btn, formulas_btn, topics_state)
    """

    def generate_full_explanation(topic_json):
        """
        Gradio callback to generate explanation using OpenAI.
        topic_json: dict of selected topic
        """
        if not topic_json:
            return "No topic selected."

        explainer = TopicExplainer()
        system_prompt = "You are a math tutor. Explain simply but clearly."
        user_template = "Here is the topic:\n{topic}\n\nExplain it step by step."

        # TopicExplainer.explain_topics_with_ai expects a dict with a "topics" list.
        payload = None
        if isinstance(topic_json, dict):
            # If this looks like a single topic dict, wrap it
            if "topics" in topic_json and isinstance(topic_json["topics"], list):
                payload = topic_json
            else:
                payload = {"topics": [topic_json]}
        else:
            # try to parse JSON string
            try:
                parsed = json.loads(topic_json)
                if isinstance(parsed, dict) and "topics" in parsed:
                    payload = parsed
                else:
                    payload = {"topics": parsed if isinstance(parsed, list) else [parsed]}
            except Exception:
                payload = {"topics": [topic_json]}

        result = explainer.explain_topics_with_ai(
            payload,
            system_prompt,
            user_template
        )

        # explain_topics_with_ai returns a dict mapping topic content -> html string.
        if isinstance(result, dict):
            # Prefer the explanation for the requested topic content
            # Try to derive the content key from the original topic
            key = None
            if isinstance(topic_json, dict):
                key = topic_json.get("content") or topic_json.get("title")
            if key and key in result:
                return result[key]
            # Fallback to first value
            try:
                return next(iter(result.values()))
            except StopIteration:
                return "_No explanation available._"

        # If result is already a string, return it
        if isinstance(result, str):
            return result

        # As a final fallback, return a JSON string representation
        try:
            return json.dumps(result, ensure_ascii=False)
        except Exception:
            return str(result)

    with gr.Column(visible=False, elem_id="topics-3pane") as root:
        with gr.Row(equal_height=True):
            # LEFT: Topics list
            with gr.Column(scale=3, elem_classes=["card-elev"]):
                gr.Markdown("### Extracted Topics")
                topics_radio = gr.Radio(
                    choices=[], label=None, interactive=True, elem_id="topics-radio"
                )

            # MIDDLE: Explanation
            with gr.Column(scale=5, elem_classes=["card-elev"]):
                gr.Markdown("### Explanation")
                with gr.Row():
                    summary_btn = gr.Button("Show Quick Summary", variant="secondary")
                    explain_btn = gr.Button("Generate Full Explanation", variant="primary")
                expl_md = gr.HTML("", elem_id="explain-md")  # changed to HTML to render MathJax

            # RIGHT: Figures
            with gr.Column(scale=4, elem_classes=["card-elev"]):
                gr.Markdown("### Related Figures")
                figs_gallery = gr.Gallery(
                    label=None, columns=2, height=420, allow_preview=True, show_label=False
                )

        with gr.Row():
            new_file_btn = gr.Button("Upload another file", variant="secondary")
            formulas_btn = gr.Button("View detected formulas", variant="secondary")

    topics_state = gr.State([])  # holds topics_with_figs (list of topic dicts)

    # ----------------------------
    # Connect explain button to TopicExplainer
    # ----------------------------
    def get_selected_topic(topics, selected_index):
        """
        Return the selected topic dict from topics_state. selected_index may be an
        integer index or a title string (value from the Radio). Handle both safely.
        """
        if not topics or selected_index is None:
            return {}

        # topics may sometimes be passed as a JSON string (from Gradio State) - try to decode
        try:
            if isinstance(topics, str):
                import json
                topics = json.loads(topics)
        except Exception:
            # if parsing fails, continue with original value
            pass

        # If selected_index is an integer, return by index
        if isinstance(selected_index, int):
            try:
                return topics[selected_index]
            except (IndexError, TypeError):
                return {}

        # If selected_index is a digit string, convert to int and use as index
        if isinstance(selected_index, str) and selected_index.isdigit():
            try:
                idx = int(selected_index)
                return topics[idx]
            except Exception:
                pass

        # If selected_index is a title string, find the matching topic by title/content
        if isinstance(selected_index, str):
            for t in topics:
                if not isinstance(t, dict):
                    continue
                title = t.get("content") or t.get("title")
                if title == selected_index:
                    return t
            return {}

        # Fallback
        return {}

    explain_btn.click(
        fn=lambda topics, idx: generate_full_explanation(get_selected_topic(topics, idx)),
        inputs=[topics_state, topics_radio],
        outputs=[expl_md]
    )

    return root, topics_radio, summary_btn, explain_btn, expl_md, figs_gallery, new_file_btn, formulas_btn, topics_state
 