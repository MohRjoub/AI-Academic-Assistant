"""Main UI for the AI Academic Assistant using Gradio (3-pane topics view)."""

import os
import time
import gradio as gr
from dotenv import load_dotenv

# processors + rendering
from interface.tabs.generate_topics.processors import FileProcessor
from interface.tabs.generate_topics.three_pane import render_three_pane_section
from interface.tabs.home.logic import show_formulas
load_dotenv()


def create_interface(icon_b64="", upload_b64="", extract_64="", brain_b64=""):
    processor = FileProcessor()

    # ---------- Upload Section ----------
    with gr.Column(visible=True, elem_id="upload-section") as upload_section:
        gr.HTML(f"""


<section class="steps-section">
  <h2>Upload.<span class="highlight">Unpack.</span>Understand</h2>
  <p>Your study journey made simple</p>
  <div class="steps-grid">
    <div class="step-card">
      <div class="step-number">01</div>
      <div class="step-icon"><img src="data:image/png;base64,{upload_b64}" alt="Upload" /></div>
      <div class="step-title">Upload Your Material </div>
      <div class="step-desc">Upload your course outline or syllabus.</div>
    </div>
    <div class="step-card">
      <div class="step-number">02</div>
      <div class="step-icon"><img src="data:image/png;base64,{extract_64}" alt="Extract" /></div>
      <div class="step-title">Extract Topics</div>
      <div class="step-desc">We’ll automatically detect and organize the main topics from your material.</div>
    </div>
    <div class="step-card">
      <div class="step-number">03</div>
      <div class="step-icon"><img src="data:image/png;base64,{brain_b64}" alt="Brain" /></div>
      <div class="step-title">Learn</div>
      <div class="step-desc">Study with AI-powered explanations and master each topic.</div>
    </div>
  </div>
</section>

<section class="section-hero">
    <h2>Upload Your <span class="brand">Course Outline</span></h2>
    <p>Automatically extract topics, generate summaries, and view formulas</p>
</section>
        """)

        file_input = gr.File(
            label="📍 Select Files",
            file_types=[".pdf", ".docx", ".pptx"],
            file_count="single",
        )
        selected_file = gr.State(None)
        analyze_btn = gr.Button("Analyze Selected File", variant="primary", visible=True, interactive=False)
    # ---------- Processing Section ----------
    with gr.Column(visible=False, elem_id="processing-section") as processing_section:
        gr.HTML("""
            <div class="processing-container">
               <h3>Analyzing Your Document</h3>
                <div class="progress-bar">
                    <div class="progress-fill"></div>
                </div>
            </div>
        """)
    scroll_helper = gr.HTML("", visible=False)  # <-- add this

    # ---------- Three-pane Topics Section ----------
    (topics_root, topics_radio, summary_btn, explain_btn,
     expl_md, figs_gallery, new_file_btn, formulas_button,
     topics_state) = render_three_pane_section()

    # ---------- Formulas Section (modal/area) ----------
    with gr.Column(visible=False, elem_id="formulas-section") as formulas_section:
        formulas_md = gr.Markdown("")

    # ------------------ Helpers in-scope ------------------
    def _title(t: dict) -> str:
        return t.get("content") or t.get("title") or "Untitled Topic"

    def _find_topic(title, topics_list):
        for t in topics_list or []:
            if _title(t) == title:
                return t
        return None

    def on_topic_selected(title, topics_list):
        t = _find_topic(title, topics_list)
        if not t:
            return "", []
        # Load mapped figures for the topic
        paths = []
        for f in (t.get("resolved_figures") or []):
            p = f.get("stored_path")
            if p and os.path.exists(p):
                paths.append(p)
        return "", paths

    def show_quick_summary(title, topics_list):
        t = _find_topic(title, topics_list)
        if not t:
            return "No topic selected."
        summary = t.get("summary") or t.get("quick_summary") or ""
        return summary or "_No summary available for this topic._"

    def generate_full_explanation(title, topics_list):
        t = _find_topic(title, topics_list)
        if not t:
            return "No topic selected."
        if t.get("explain"):
            return t["explain"]
        # Fallback to source paragraph until LLM hook is wired
        para = ""
        return para or "The explaination is still in progress."

    # ------------------ Core file processing ------------------
    def process_file(file):
        if not file:
            return [
                gr.update(visible=True),   # upload
                gr.update(visible=False),  # processing
                gr.update(visible=False),  # topics_root
                gr.update(visible=False),  # formulas
                "",                        # expl_md
                [],                        # figs_gallery
                gr.update(choices=[], value=None),  # topics_radio
                []                         # topics_state
            ]

        # show "processing"
        yield [
            gr.update(visible=True),
            gr.update(visible=True),
            gr.update(visible=False),
            gr.update(visible=False),
            "",
            [],
            gr.update(choices=[], value=None),
            []
        ]
        time.sleep(0.3)

        result = processor.process_file(file)

        if "error" in result:
            return [
                gr.update(visible=True),
                gr.update(visible=False),
                gr.update(visible=False),
                gr.update(visible=False),
                f"# Error: {result['error']}",
                [],
                gr.update(choices=[], value=None),
                []
            ]

        topics_mapped = result.get("topics_mapped") or result.get(
            "topics", {}).get("topics", [])
        choices = [_title(t) for t in topics_mapped]

        # Show the 3-pane with fresh state, empty middle/right until a topic is clicked
        yield [
            gr.update(visible=False),      # upload
            gr.update(visible=False),      # processing
            gr.update(visible=True),       # topics_root
            gr.update(visible=False),      # formulas hidden
            "",                            # expl_md cleared
            [],                            # figs_gallery cleared
            gr.update(choices=choices, value=None),  # topics_radio
            topics_mapped                  # topics_state
        ]

    def reset_interface():
        return [
            gr.update(visible=True),   # upload
            gr.update(visible=False),  # processing
            gr.update(visible=False),  # topics_root
            gr.update(visible=False),  # formulas
            "",                        # expl_md
            [],                        # figs_gallery
            gr.update(choices=[], value=None),  # topics_radio
            []                         # topics_state
        ]
    def _scroll_to_processing():
        return gr.update(
            value="<script>document.getElementById('processing-section')?.scrollIntoView({behavior:'smooth', block:'start'});</script>"
        )

    # ------------------ Wiring ------------------
    # When a file is chosen, just store it and enable the Analyze button
    def on_file_chosen(f):
        # enable only if user actually selected a file
        return f, gr.update(interactive=bool(f))

    file_input.change(
        fn=on_file_chosen,
        inputs=[file_input],
        outputs=[selected_file, analyze_btn],
    )

    # Run the full pipeline only when the user clicks Analyze
    # disable button (optional), scroll, then run process_file
    analyze_btn.click(
        lambda: gr.update(interactive=False, value="Analyzing…"),
        None, [analyze_btn]
    ).then(
        _scroll_to_processing, None, [scroll_helper]
    ).then(
        process_file,
        [selected_file],
        [
            upload_section, processing_section, topics_root, formulas_section,
            expl_md, figs_gallery, topics_radio, topics_state
        ]
    ).then(
        lambda: gr.update(interactive=True, value="Re-analyze"),
        None, [analyze_btn]
    )



    topics_radio.change(
        fn=on_topic_selected,
        inputs=[topics_radio, topics_state],
        outputs=[expl_md, figs_gallery]
    )

    summary_btn.click(
        fn=show_quick_summary,
        inputs=[topics_radio, topics_state],
        outputs=[expl_md]
    )

    explain_btn.click(
        fn=generate_full_explanation,
        inputs=[topics_radio, topics_state],
        outputs=[expl_md]
    )

    new_file_btn.click(
        fn=reset_interface,
        inputs=[],
        outputs=[
            upload_section, processing_section, topics_root, formulas_section,
            expl_md, figs_gallery, topics_radio, topics_state
        ]
    )

    formulas_button.click(
        fn=show_formulas,
        inputs=[],
        outputs=[formulas_section, formulas_md]
    )

    return upload_section, processing_section, topics_root, formulas_section
