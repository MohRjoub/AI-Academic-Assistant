import gradio as gr
import base64
import os
from constants import UPLOAD_ICON, CALENDAR_ICON, BRAIN_ICON


icon_path = "interface/icon.png"  # added the path of the icon

if os.path.exists(icon_path):
    with open(icon_path, "rb") as f:
        icon = base64.b64encode(f.read()).decode("utf-8")
else:
    icon = ""  # fallback if icon is missing



# CSS loading
style_path = os.path.join(os.path.dirname(__file__), "style.css")
with open(style_path, "r") as f:
    css = f.read()    
#for Uploading to make sure it uploaded successfully or not ---- may use it as verification of file type 
def handle_upload(files):
    if not files:
        return " No files uploaded."
    names = [file.name for file in files]
    return " Uploaded files:\n" + "\n".join(names)

with gr.Blocks(css=css) as demo:
        # Hero Section
        with gr.TabItem("Home"):
            with gr.Column():  # ← ensures content gets rendered properly
                gr.HTML(f"""
                <section class="hero">
                    <div class="icon-badge">
                        <img class="wiggle-icon" src="data:image/png;base64,{icon}" />
                        <span style="font-weight: 500; color: #1d4ed8; font-size: 0.95rem;">AI-Academic Assistant</span>
                    </div>
                    <h1>Your Personal <span class="gradient-text">Study Assistant</span></h1>
                    <p>Transform your course outlines into personalized study plans. Get instant, simplified explanations. Make learning effortless with AI that understands how you study best.</p>
                    <div style="margin-top: 32px;">
                        <button style="background: linear-gradient(to right, #3b82f6, #6366f1); color: white; padding: 12px 28px; border-radius: 9999px; font-size: 1rem; font-weight: 600; border: none; cursor: pointer;"
                                onclick="document.querySelectorAll('.svelte-tabs-tab')[1]?.click()">
                            🚀 Start Learning Smarter
                        </button>
                        <button style="margin-left: 16px; background: white; padding: 12px 28px; border-radius: 9999px; font-size: 1rem; font-weight: 600; border: 1px solid #cbd5e1; cursor: pointer;">See How It Works</button>
                    </div>
                </section>
                <section class="steps-section">
                    <h2>Simple. <span class="highlight">Smart</span>. Sharp.</h2>
                    <p>Get started in just 3 easy steps</p>
                    <div class="steps-grid">
                        <div class="step-card">
                            <div class="step-number">01</div>
                            <div class="step-icon">{UPLOAD_ICON}</div>
                            <div class="step-title">Upload Your Course</div>
                            <div class="step-desc">Simply upload your course outline or syllabus. Our AI will analyze and understand your curriculum.</div>
                        </div>
                        <div class="step-card">
                            <div class="step-number">02</div>
                            <div class="step-icon">{CALENDAR_ICON}</div>
                            <div class="step-title">Get Your Study Plan</div>
                            <div class="step-desc">Receive a personalized study schedule with topics broken down into manageable learning sessions.</div>
                        </div>
                        <div class="step-card">
                            <div class="step-number">03</div>
                            <div class="step-icon">{BRAIN_ICON}</div>
                            <div class="step-title">Learn</div>
                            <div class="step-desc">Study with AI-powered explanations and understand every small detail as you master each topic.</div>
                        </div>
                    </div>
                </section>
                """)

        with gr.TabItem(" Upload"):
            with gr.Column(elem_id="upload-section", visible=True) as upload_section:
                gr.HTML("""
                <section style="padding: 80px 10%; text-align:center; background-color: #ffffff;">
                    <h2 style="font-size: 2.25rem; font-weight: bold; color: #1e293b; margin-bottom: 12px;">
                        Upload Your <span style="color:#3b82f6;">Course Outline</span>
                    </h2>
                    <p style="font-size: 1.1rem; color: #64748b; margin-bottom: 40px;">
                        Upload your syllabus (PDF or DOCX) to generate a personalized study plan tailored to your topics and deadlines.
                    </p>
                """)
                file_input = gr.File(label="Select Files", file_types=[".pdf", ".docx", ".pptx"], file_count="multiple") # To have the ability of choose multiple files 
                continue_btn = gr.Button("Continue to Study Plan", size="lg")
                uploaded_file_info = gr.Textbox(label="Uploaded file name", visible=False)
                gr.HTML("</section>")

        # Next section (hidden by default)
        with gr.Column(elem_id="next-section", visible=False) as next_section:
            gr.HTML("""
            <section style="padding: 80px 10%; text-align:center; background-color: #f0fdf4;">
                <h2 style="font-size: 2.25rem; font-weight: bold; color: #15803d;">
                    🎯 Let’s Build Your Study Plan!
                </h2>
                <p style="font-size: 1.1rem; color: #475569;">
                    We’re processing your file and getting ready to help you learn smarter. 🚀
                </p>
            </section>
            """)

    # Define actions AFTER both components exist
        def go_to_next():
            return gr.update(visible=False), gr.update(visible=True)


        continue_btn.click(fn=go_to_next, inputs=[], outputs=[upload_section, next_section])


        def display_filename(file):
            if file is None:
                return gr.update(value="", visible=False)
            return gr.update(value=f"Uploaded: {file.name}", visible=True)

        file_input.change(fn=handle_upload, inputs=file_input, outputs=uploaded_file_info)


demo.launch()
