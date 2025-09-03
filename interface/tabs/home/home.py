import gradio as gr
import time
from interface.tabs.generate_topics.processors import FileProcessor
from interface.tabs.generate_topics.topics import render_topics, render_topics_section, save_processor_output
from interface.tabs.generate_topics.topics import Topic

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
      <div class="step-desc">Study with AI‑powered explanations and master each topic.</div>
    </div>
  </div>
</section>

<section class="section-hero">
    <div class="badge">AI Academic Assistant</div>
    <h2>Upload Your <span class="brand">Course Outline</span></h2>
    <p>Automatically extract topics</p>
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
            <p>Processing your file...</p>
        </div>
        ''')

    # --- Topics Section ---
    results_section, topics_html, new_file_btn = render_topics_section()

    # --- Functions ---
    def process_file(file):
        print("[home.process_file] STEP 1: Called with file:", file, flush=True)
        if not file:
            print("[home.process_file] STEP 2: No file provided.", flush=True)
            return [
                gr.update(visible=True),
                gr.update(visible=False),
                gr.update(visible=False),
                "",
            ]

        print("[home.process_file] STEP 3: Yielding processing UI...", flush=True)
        yield [
            gr.update(visible=False),
            gr.update(visible=True),
            gr.update(visible=False),
            "",
        ]
        time.sleep(2)

        print("[home.process_file] STEP 4: Calling processor.process_file...", flush=True)
        result = processor.process_file(file)
        print("[home.process_file] STEP 5: Result from processor:", result, flush=True)
        # Save processor output before any rendering or error
        save_processor_output(result)
        if "error" in result:
            print("[home.process_file] STEP 6: Error in result.", flush=True)
            return [
                gr.update(visible=True),
                gr.update(visible=False),
                gr.update(visible=False),
                f"# Error: {result['error']}"
            ]

        topics_data = result.get("topics", {}).get("topics", [])
        print("[home.process_file] STEP 7: Rendering topics...", flush=True)
        # Convert dicts to Topic objects if needed
        topic_objs = []
        for t in topics_data:
            if isinstance(t, dict):
                topic_objs.append(Topic(
                    title=t.get("content", t.get("title", "Untitled Topic")),
                    description=t.get("paragraph", t.get("description", "No description.")),
                    summary=t.get("summary", "Summary not available."),
                    explain=t.get("explain", "Explanation not available.")
                ))
            else:
                topic_objs.append(t)
        topics_html_content = render_topics(topic_objs)

        print("[home.process_file] STEP 8: Yielding final UI update.", flush=True)
        yield [
            gr.update(visible=False),
            gr.update(visible=False),
            gr.update(visible=True),
            topics_html_content
        ]

    def reset_interface():
        return [
            gr.update(visible=True),
            gr.update(visible=False),
            gr.update(visible=False),
            "",
        ]

    # --- Wire Events ---
    file_input.change(
        fn=process_file,
        inputs=[file_input],
        outputs=[upload_section, processing_section, results_section, topics_html]
    )
    new_file_btn.click(
        fn=reset_interface,
        inputs=[],
        outputs=[upload_section, processing_section, results_section, topics_html]
    )

    return upload_section, processing_section, results_section
