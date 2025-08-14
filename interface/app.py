import gradio as gr
import base64
import os
from constants import ALLOWED_EXPLAINATION_LINES,EXPLANATION_TOPICS
from tabs.chat.chat import get_chat_tab
from tabs.generatTopics.topics import get_topics_tab
from tabs.plan.plan import get_study_plan_tab
from tabs.summarization.summarization import get_summarization_tab
# Paths to icons
icon_path = "interface/assets/homePage.png"
Upload_path = "interface/assets/Upload.png"
Calender_path = "interface/assets/Calender.png"
Brain_path = "interface/assets/Brain.png"

def encode_image_to_base64(path):
    if os.path.exists(path):
        with open(path, "rb") as f:
            return base64.b64encode(f.read()).decode("utf-8")
    return ""
icon = encode_image_to_base64(icon_path)  # Homepage icon — no emoji fallback
UPLOAD = encode_image_to_base64(Upload_path)
CALENDAR= encode_image_to_base64(Calender_path)
BRAIN= encode_image_to_base64(Brain_path)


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
                        <div class="step-icon" style="text-align: center;">
                            <img src="data:image/png;base64,{UPLOAD}" alt="Upload Icon" style="width: 48px; height: 48px; display: block; margin: 0 auto;" />
                        </div>
                        <div class="step-title">Upload Your Course</div>
                        <div class="step-desc">
                            Simply upload your course outline or syllabus. Our AI will analyze and understand your curriculum.
                        </div>
                        </div>

                        <div class="step-card">
                            <div class="step-number">02</div>
                            <div class="step-icon" style="text-align: center;">
                                 <img src="data:image/png;base64,{CALENDAR}" alt="Calender Icon" style="width: 48px; height: 48px; display: block; margin: 0 auto;" />
                            </div>
                            <div class="step-title">Get Your Study Plan</div>
                            <div class="step-desc">Receive a personalized study schedule with topics broken down into manageable learning sessions.</div>
                        </div>
                        <div class="step-card">
                            <div class="step-number">03</div>
                            <div class="step-icon" style="text-align: center;">
                                 <img src="data:image/png;base64,{BRAIN}" alt="Brain Icon" style="width: 48px; height: 48px; display: block; margin: 0 auto;" />
                            </div>
                            <div class="step-title">Learn</div>
                            <div class="step-desc">Study with AI-powered explanations and understand every small detail as you master each topic.</div>
                        </div>
                    </div>
                </section>
                """)

        with gr.TabItem("Upload"):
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

        with gr.TabItem("Explain"):
            with gr.Column(elem_id="explanation-section"):
                gr.HTML("""
                <section class="explanation-section">
                    <h2> AI Explanation</h2>
                    <p>Explore simplified explanations for each topic in your uploaded document.</p>
                </section>
                """)

                doc_name_display = gr.Textbox(label="Document", interactive=False, value="example_outline.pdf")
                topic_dropdown = gr.Dropdown(
                    choices=EXPLANATION_TOPICS,
                    label="Select Section",
                    interactive=True
                )
                explanation_output = gr.Textbox(
                    label="Explanation",
                    lines=ALLOWED_EXPLAINATION_LINES,
                    interactive=False,
                    placeholder="AI explanation will appear here..."
                )
                reexplain_btn = gr.Button(" Re-explain Section")
                gr.HTML("</section>")

                # Simulated backend logic
                def mock_explanation(topic):
                    return f"This is a simulated explanation for: {topic}. The AI will provide detailed insights once connected to backend."

                topic_dropdown.change(mock_explanation, inputs=topic_dropdown, outputs=explanation_output)
                reexplain_btn.click(mock_explanation, inputs=topic_dropdown, outputs=explanation_output)
                
        with gr.TabItem("Summarization"):
           with gr.Column():
            get_summarization_tab()
        with gr.TabItem("chatbot "):
           with gr.Column():
            get_chat_tab()  
        with gr.TabItem("study plane"):
           with gr.Column():
            get_study_plan_tab()  
        with gr.TabItem("topics"):
           with gr.Column():     
            get_topics_tab()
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
