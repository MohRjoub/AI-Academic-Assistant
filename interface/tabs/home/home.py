"""Home tab UI for the AI Academic Assistant.

This module defines the layout and HTML content for the Home tab,
which serves as the landing page with branding, a hero section,
and a step-by-step guide for using the platform.
"""
import gradio as gr


def get_home_tab(
        icon_b64: str,
        upload_b64: str,
        calendar_b64: str,
        brain_b64: str):
    """Render the Home tab with branding, a hero banner, and usage steps.

    Args:
        icon_b64 (str): Base64 string for the logo icon.
        upload_b64 (str): Base64 string for the upload step icon.
        calendar_b64 (str): Base64 string for the calendar step icon.
        brain_b64 (str): Base64 string for the brain step icon.

    Returns:
        None: This function builds the UI using Gradio components.
    """
    with gr.TabItem("Home"):
        with gr.Column():
            gr.HTML(f"""
<section class="hero">
  <div class="icon-badge">
    <img class="wiggle-icon" src="data:image/png;base64,{icon_b64}" />
    <span class="brand-pill">AI-Academic Assistant</span>
  </div>

  <h1>Your Personal <span class="gradient-text">Study Assistant</span></h1>
  <p>Transform your course outlines into personalized study plans. Get instant, simplified explanations.</p>

  <div class="cta-row">
    <button class="btn btn-primary" onclick="document.querySelectorAll('.svelte-tabs-tab')[1]?.click()">🚀 Start Learning Smarter</button>
    <button class="btn btn-ghost">See How It Works</button>
  </div>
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
""")
