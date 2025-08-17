"""Upload Tab Module.

This module defines the upload tab of the AI Academic Assistant interface.
It allows users to upload course outlines (PDF, DOCX, PPTX) and prepares
the input for generating personalized study plans.
"""
import gradio as gr


def get_upload_tab():
    """Render the 'Upload' tab in the UI.

    Creates a tab section where the user can upload course outlines or
    syllabi. Displays an upload form, a continue button, and a placeholder
    section for the next step.
    """
    with gr.TabItem("Upload"):
        with gr.Column(elem_id="upload-section", visible=True) as upload_section:
            gr.HTML("""
            <section class="section-hero upload-hero">
                <div class="badge">AI‑Academic Assistant</div>
                <h2>Upload Your <span class="brand">Course Outline</span></h2>
                <p>Upload your syllabus (PDF, DOCX, PPTX) to generate a personalized study plan.</p>
            </section>
            """)
            file_input = gr.File(
                label="Select Files",
                file_types=[".pdf", ".docx", ".pptx"],
                file_count="multiple"
            )
            continue_btn = gr.Button("Continue to Study Plan", size="lg")
            uploaded_file_info = gr.Textbox(
                label="Uploaded file name", visible=False)

        with gr.Column(elem_id="next-section", visible=False) as next_section:
            gr.HTML("""
            <section class="upload-next">
                <h2>🎯 Let’s Build Your Study Plan!</h2>
                <p>We’re processing your file and getting ready to help you learn smarter. 🚀</p>
            </section>
            """)

        # handlers
        def handle_upload(files):
            if not files:
                return "No files uploaded."
            names = [f.name for f in files]
            return "Uploaded files:\n" + "\n".join(names)

        def go_to_next():
            return gr.update(visible=False), gr.update(visible=True)

        # pylint: disable=no-member
        file_input.change(fn=handle_upload, inputs=file_input,
                          outputs=uploaded_file_info)
        continue_btn.click(fn=go_to_next, inputs=[], outputs=[
                           upload_section, next_section])
