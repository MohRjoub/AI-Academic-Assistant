import gradio as gr
import time
from ..generate_topics.processors import FileProcessor
from ..generate_topics.topics import render_topics
from ..generate_topics.models import Topic

def create_interface():
    processor = FileProcessor()
    
    with gr.Column(visible=True, elem_id="upload-section") as upload_section:
        gr.HTML('''
        <section class="section-hero">
            <div class="badge">AI Academic Assistant</div>
            <h2>Upload Your <span class="brand">Course Outline</span></h2>
            <p>Automatically extract topics </p>
        </section>
        ''')
        
        file_input = gr.File(
            label="📍 Select Files",
            file_types=[".pdf", ".docx", ".pptx"],
            file_count="single",
            elem_classes="file-input"
        )
    
    with gr.Column(visible=False, elem_id="processing-section") as processing_section:
        gr.HTML('''
        <div class="processing-container">
            <div class="spinner"></div>
            <h3>Analyzing Your Document</h3>
            <p>Processing your file...</p>
        </div>
        ''')
    
    with gr.Column(visible=False, elem_id="results-section") as results_section:
        topics_html = gr.HTML()
        figures_gallery = gr.Gallery(label="Extracted Figures")
        new_file_btn = gr.Button("Upload Another File", variant="secondary", elem_id="new-file-btn")

    def process_file(file):
        print("[process_file] STEP 1: Function entered", flush=True)
        try:
            if not file:
                print("[process_file] STEP 2: No file provided.", flush=True)
                return [
                    gr.update(visible=True),
                    gr.update(visible=False), 
                    gr.update(visible=False),
                    "",
                    [],
                    "# Please upload a file"
                ]
            print("[process_file] STEP 3: Yielding processing UI...", flush=True)
            yield [
                gr.update(visible=False),
                gr.update(visible=True),
                gr.update(visible=False),
                "",
                [],
                "# Processing..."
            ]
            print("[process_file] STEP 4: After yield, before sleep", flush=True)
            time.sleep(2)
            print("[process_file] STEP 5: Calling processor.process_file...", flush=True)
            result = processor.process_file(file)
            print("[process_file] STEP 6: Result from processor:", result, flush=True)
            if "error" in result:
                print("[process_file] STEP 7: Error in result.", flush=True)
                yield [
                    gr.update(visible=True),
                    gr.update(visible=False),
                    gr.update(visible=False),
                    "",
                    [],
                    f"# Error\n\n{result['error']}"
                ]
            else:
                print("[process_file] STEP 8: Preparing topics and figures for UI...", flush=True)
                topics_data = result.get("topics", {}).get("topics", [])
                topics = []
                for t in topics_data:
                    topics.append(Topic(
                        title=t.get("content", "Untitled Topic"),
                        description=t.get("paragraph", "No description."),
                        summary="Summary not available."
                    ))
                topics_html_str = render_topics(topics) if topics else "No topics."
                figures = []
                if isinstance(result.get("figures"), dict):
                    for slide, paths in result["figures"].items():
                        figures.extend(paths)
                elif isinstance(result.get("figures"), list):
                    figures = result["figures"]
                print("[process_file] STEP 9: Yielding final UI update.", flush=True)
                yield [
                    gr.update(visible=False),
                    gr.update(visible=False),
                    gr.update(visible=True),
                    topics_html_str,
                    figures,
                    ""
                ]
            print("[process_file] STEP 10: End of function.", flush=True)
        except Exception as e:
            print(f"[process_file] STEP ERROR: Exception: {e}", flush=True)
            yield [
                gr.update(visible=True),
                gr.update(visible=False),
                gr.update(visible=False),
                "",
                [],
                f"# Error\n\n{str(e)}"
            ]

    def reset_interface():
        return [
            gr.update(visible=True),
            gr.update(visible=False),
            gr.update(visible=False),
            "",
            [],
            "# Please upload a file"
        ]

    file_input.change(
        fn=process_file,
        inputs=[file_input],
        outputs=[upload_section, processing_section, results_section, topics_html, figures_gallery]
    )

    new_file_btn.click(
        fn=reset_interface,
        inputs=[],
        outputs=[upload_section, processing_section, results_section, topics_html, figures_gallery]
    )

    return upload_section, processing_section, results_section