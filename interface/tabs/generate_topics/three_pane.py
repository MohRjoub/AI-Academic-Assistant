# interface/tabs/generate_topics/three_pane.py
import gradio as gr


def render_three_pane_section():
    """
    Returns: (root, topics_radio, summary_btn, explain_btn, expl_md, 
    figs_gallery, new_file_btn, formulas_btn, topics_state)
    """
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
                    summary_btn = gr.Button(
                        "Show Quick Summary", variant="secondary")
                    explain_btn = gr.Button(
                        "Generate Full Explanation", variant="primary")
                expl_md = gr.Markdown("", elem_id="explain-md")

            # RIGHT: Figures
            with gr.Column(scale=4, elem_classes=["card-elev"]):
                gr.Markdown("### Related Figures")
                figs_gallery = gr.Gallery(
                    label=None, columns=2, height=420, allow_preview=True, show_label=False
                )

        with gr.Row():
            new_file_btn = gr.Button(
                "Upload another file", variant="secondary")
            formulas_btn = gr.Button(
                "View detected formulas", variant="secondary")

    topics_state = gr.State([])  # holds topics_with_figs (list of topic dicts)
    return root, topics_radio, summary_btn, explain_btn, expl_md, figs_gallery, new_file_btn, formulas_btn, topics_state
