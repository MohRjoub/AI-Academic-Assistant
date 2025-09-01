import gradio as gr
import time
from ..generate_topics.processors import FileProcessor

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
        new_file_btn = gr.Button("Upload Another File", variant="secondary", elem_id="new-file-btn")
    
    def process_file(file):
        if not file:
            return [
                gr.update(visible=True),
                gr.update(visible=False), 
                gr.update(visible=False),
                "",
                "# Please upload a file"
            ]
        
        yield [
            gr.update(visible=False),
            gr.update(visible=True),
            gr.update(visible=False),
            "",
            "# Processing..."
        ]
        
        time.sleep(2)
        
        result = processor.process_file(file)
        
        if "error" in result:
            yield [
                gr.update(visible=True),
                gr.update(visible=False),
                gr.update(visible=False),
                "",
                f"# Error\n\n{result['error']}"
            ]
        else:
            yield [
                gr.update(visible=False),
                gr.update(visible=False),
                gr.update(visible=True),
                result["topics_html"]         
                ]
    
    def reset_interface():
        return [
            gr.update(visible=True),
            gr.update(visible=False),
            gr.update(visible=False),
            "",
            "# Please upload a file"
        ]
    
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