"""Explain Tab UI for the AI Academic Assistant.

This module renders the 'Explain' tab with a left-hand topic list
and a right-hand scrollable explanation card.
"""
import gradio as gr


def get_explain_tab(explanation_tree: dict[str, list[str]]):
    """Render the Explain tab with a left topic list and right scrollable card."""
    with gr.TabItem("Explain"):
        gr.HTML("""
                <section class="explain-hero">
                    <div class="badge">AI‑Academic Assistant</div>
                    <h2>Your <span class="brand">Explain</span> Space</h2>
                    <p>Pick a topic on the left. The explanation appears on the right inside a smooth, scrollable card.</p>
                </section>
                """)

        with gr.Row(elem_id="explain-wrapper"):
            with gr.Column(scale=1, min_width=260, elem_id="explain-left"):
                radios = []
                for head, topics in explanation_tree.items():
                    with gr.Accordion(head, open=True, elem_classes=["head-accordion"]):
                        r = gr.Radio(
                            choices=topics,
                            label=None,
                            interactive=True,
                            elem_classes=["topic-radio"]
                        )
                        radios.append((r, head))

            with gr.Column(scale=3, elem_id="explain-right"):
                explanation_md = gr.Markdown(
                    value="Select a topic to see the explanation…",
                    elem_id="explain-card"
                )
                reexplain_btn = gr.Button(
                    "Re-explain", variant="primary", elem_id="reexplain-btn"
                )

        def mock_explanation(topic: str | None, section_title: str) -> str:
            if not topic:
                return "Select a topic to see the explanation…"
            return (
                f"### {section_title} › {topic}\n\n"
                "This is a simulated explanation. The AI will provide detailed "
                "insights once connected to the backend.\n\n" + (
                    "Detailed content " * 160))

        for r, head in radios:
            r.change(  # pylint: disable=no-member
                mock_explanation, inputs=[r, gr.State(head)], outputs=explanation_md
            )

        if radios:
            first_r, first_head = radios[0]
            reexplain_btn.click(  # pylint: disable=no-member
                mock_explanation,
                inputs=[first_r, gr.State(first_head)],
                outputs=explanation_md,
            )
