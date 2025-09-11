"""Home tab interface for the AI Academic Assistant using Gradio."""

import gradio as gr
import time
from dotenv import load_dotenv

# processors + rendering
from interface.tabs.generate_topics.processors import FileProcessor
from interface.tabs.generate_topics.topics import (
    render_topics,
    render_topics_section,
    save_processor_output,
    Topic,
)

# utils
from app.utils.summary_utils import summarize_topics, simple_summarize_text
from interface.tabs.home.logic import show_formulas  # for formulas button


load_dotenv()


def create_interface(icon_b64="", upload_b64="", calendar_b64="", brain_b64=""):
    processor = FileProcessor()

    # --- Upload Section with Hero + Step Cards ---
    with gr.Column(visible=True, elem_id="upload-section") as upload_section:
        gr.HTML(f"""
<section class="hero">
  <div class="icon-badge">
    <img class="wiggle-icon" src="data:image/png;base64,{icon_b64}" />
    <span class="brand-pill">AI-Academic Assistant</span>
  </div>
  <h1>Your Personal <span class="gradient-text">Study Assistant</span></h1>
  <p>Transform your course outlines into personalized study plans. Get instant, simplified explanations.</p>
</section>

<section class="steps-section">
  <h2>Simple. <span class="highlight">Smart</span>. Sharp.</h2>
  <p>Get started in just 3 easy steps</p>
  <div class="steps-grid">
    <div class="step-card">
      <div class="step-number">01</div>
      <div class="step-icon"><img src="data:image/png;base64,{upload_b64}" alt="Upload" /></div>
      <div class="step-title">Upload Your Course</div>
      <div class="step-desc">Upload your course outline or syllabus.</div>
    </div>
    <div class="step-card">
      <div class="step-number">02</div>
      <div class="step-icon"><img src="data:image/png;base64,{calendar_b64}" alt="Calendar" /></div>
      <div class="step-title">Get Your Study Plan</div>
      <div class="step-desc">Receive a personalized schedule with manageable sessions.</div>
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
    <div class="badge">AI Academic Assistant</div>
    <h2>Upload Your <span class="brand">Course Outline</span></h2>
    <p>Automatically extract topics, generate summaries, and view formulas</p>
</section>
        """)

        file_input = gr.File(
            label="📍 Select Files",
            file_types=[".pdf", ".docx", ".pptx"],
            file_count="single",
        )

    # --- Processing Section ---
    with gr.Column(visible=False, elem_id="processing-section") as processing_section:
        gr.HTML('''
        <div class="processing-container">
            <div class="spinner"></div>
            <h3>Analyzing Your Document</h3>
            <p>Processing your file, generating summaries and formulas...</p>
        </div>
        ''')

    # --- Topics Section (with formulas button) ---
    results_section, topics_html, new_file_btn, formulas_button = render_topics_section()

    # --- Formulas Section ---
    with gr.Column(visible=False, elem_id="formulas-section") as formulas_section:
        formulas_md = gr.Markdown("")

    # ------------------ Logic ------------------
    def process_file(file):
        if not file:
            return [
                gr.update(visible=True),
                gr.update(visible=False),
                gr.update(visible=False),
                gr.update(visible=False),
                "",
            ]

        # show "processing"
        yield [
            gr.update(visible=False),
            gr.update(visible=True),
            gr.update(visible=False),
            gr.update(visible=False),
            "",
        ]
        time.sleep(2)

        result = processor.process_file(file)
        save_processor_output(result)

        if "error" in result:
            return [
                gr.update(visible=True),
                gr.update(visible=False),
                gr.update(visible=False),
                gr.update(visible=False),
                f"# Error: {result['error']}"
            ]

        topics_data = result.get("topics", {}).get("topics", [])

        # Apply summarization
        topics_data = summarize_topics(topics_data)

        # Convert dicts -> Topic objects
        topic_objs = []
        for t in topics_data:
            if isinstance(t, dict):
                summary_text = t.get("summary", "")
                paragraph_text = t.get("paragraph", "")

                if not summary_text or summary_text == "No summary available":
                    summary_text = simple_summarize_text(paragraph_text)

                topic_objs.append(Topic(
                    title=t.get("content", t.get("title", "Untitled Topic")),
                    description="",
                    summary=summary_text,
                    explain=paragraph_text
                ))
            else:
                topic_objs.append(t)

        topics_html_content = render_topics(topic_objs)

        yield [
            gr.update(visible=False),
            gr.update(visible=False),
            gr.update(visible=True),
            gr.update(visible=False),  # hide formulas until clicked
            topics_html_content
        ]

    def reset_interface():
        return [
            gr.update(visible=True),
            gr.update(visible=False),
            gr.update(visible=False),
            gr.update(visible=False),
            "",
        ]

    # ------------------ Wiring ------------------
    file_input.change(
        fn=process_file,
        inputs=[file_input],
        outputs=[upload_section, processing_section, results_section, formulas_section, topics_html]
    )

    new_file_btn.click(
        fn=reset_interface,
        inputs=[],
        outputs=[upload_section, processing_section, results_section, formulas_section, topics_html]
    )

    formulas_button.click(
        fn=show_formulas,
        inputs=[],
        outputs=[formulas_section, formulas_md]
    )

    return upload_section, processing_section, results_section, formulas_section
