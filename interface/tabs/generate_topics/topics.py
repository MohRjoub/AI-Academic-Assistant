
import gradio as gr
from interface.tabs.generate_topics.models import Topic
import os
import json
import html
import uuid

EXAMPLE_TOPICS = [
    Topic(title=f"Topic {i+1}",
          description=f"This is a description for topic {i+1}",
          summary=f"This is the summary paragraph for topic {i+1}",
          explain=f"explain {i+1}")
    for i in range(6)
]


def render_topics(topics: list[Topic]) -> str:
    html_output = '<div class="cards-container">'
    for idx, topic in enumerate(topics):
        title_clean = html.escape(topic.title)
        summary_clean = html.escape(topic.summary).replace('\n', '<br>')
        explain_clean = html.escape(topic.explain).replace('\n', '<br>')

        has_summary = topic.summary and topic.summary != "No summary available" and topic.summary != "Summary not available."

        html_output += f"""
        <div class="card" id="card-{idx}">
            <h2 id="title-{idx}">{title_clean}</h2>
            <div id="content-{idx}" style="display:none; margin-top:15px; padding:15px; background:#f8f9fa; border-radius:8px; border-left:4px solid #3498db;"></div>
            <div class="card-actions">
        """

        if has_summary:
            html_output += f"""
                <button class="summary-btn" id="summary-btn-{idx}" onclick="
                    document.getElementById('content-{idx}').innerHTML = `{summary_clean}`;
                    document.getElementById('content-{idx}').style.display = 'block';
                ">
                    Quick Summary
                </button>
                <button class="full-btn" id="full-btn-{idx}" onclick="
                    document.getElementById('content-{idx}').innerHTML = `{explain_clean}`;
                    document.getElementById('content-{idx}').style.display = 'block';
                ">
                    Full Explanation
                </button>
            """
        else:
            html_output += f"""
                <button class="full-btn" id="full-btn-{idx}" onclick="
                    document.getElementById('content-{idx}').innerHTML = `{explain_clean}`;
                    document.getElementById('content-{idx}').style.display = 'block';
                ">
                    Full Explanation
                </button>
            """

        html_output += """
            </div>
        </div>
        """

    html_output += "</div>"
    return html_output


def render_topics_section(topics: list[Topic] = None):
    with gr.Column(visible=False, elem_id="results-section") as results_section:
        gr.HTML(
            """
            <section class="section-hero">
              <div class="badge">AI-Academic Assistant</div>
              <h1>Extracted <span class="brand">Topics</span></h1>
              <p>Explore topics extracted from your course materials</p>
            </section>
            """
        )
        topics_html = gr.HTML(render_topics(
            topics) if topics else "<p>No topics found.</p>")
        new_file_btn = gr.Button(
            "Upload Another File", variant="secondary", elem_id="new-file-btn")
        formulas_button = gr.Button("Show Formulas", variant="secondary")

    return results_section, topics_html, new_file_btn, formulas_button


def save_processor_output(result, folder="outputs"):
    os.makedirs(folder, exist_ok=True)

    subset = {
        "topics": result.get("topics"),
        "topic_titles": result.get("topic_titles"),
        "pdf_path": result.get("pdf_path"),
        "file_type": result.get("file_type"),
    }

    out_path = os.path.join(folder, f"resultsa_{uuid.uuid4().hex[:8]}.json")
    with open(out_path, "w", encoding="utf-8") as f:
        json.dump(subset, f, ensure_ascii=False, indent=2)
    return out_path
