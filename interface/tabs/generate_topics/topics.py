"""Generate/Search topics UI tab.

This tab lets users search through example topics and open a quick summary
or the full explanation in a new tab.
"""
import gradio as gr

TOPICS = [
    {
        "title": "Topic 1",
        "desc": "This is a description for topic 1",
        "url": (
            "https://example.com/"
            "topic1"
        ),
    },
    {
        "title": "Topic 2",
        "desc": "This is a description for topic 2",
        "url": (
            "https://example.com/"
            "topic2"
        ),
    },
    {
        "title": "Topic 3",
        "desc": "This is a description for topic 3",
        "url": (
            "https://example.com/"
            "topic3"
        ),
    },
    {
        "title": "Topic 4",
        "desc": "This is a description for topic 4",
        "url": (
            "https://example.com/"
            "topic4"
        ),
    },
    {
        "title": "Topic 5",
        "desc": "This is a description for topic 5",
        "url": (
            "https://example.com/"
            "topic5"
        ),
    },
    {
        "title": "Topic 6",
        "desc": "This is a description for topic 6",
        "url": (
            "https://example.com/"
            "topic6"
        ),
    },
]


def search_topics(query: str) -> str:
    """Return HTML cards matching the search query."""
    query_lower = query.lower()
    matching_html = '<div class="cards-container">'
    for topic in TOPICS:
        if query_lower in topic["title"].lower(
        ) or query_lower in topic["desc"].lower():
            matching_html += f"""
            <div class="card">
                <h2>{topic["title"]}</h2>
                <p>{topic["desc"]}</p>
                <button class="summary-btn"
                    onclick="window.open('{topic["url"]}', '_blank')">
                    Quick Summary
                </button>
                <button class="full-btn"
                  onclick="window.open('{topic["url"]}', '_blank')">
                  Full Explanation
                </button>
            </div>
            """
    matching_html += '</div>'
    return matching_html


def get_topics_tab() -> None:
    """Render the Generate Topics tab content."""
    with gr.TabItem("Generate Topics"):
        gr.HTML(
            """
            <section class="section-hero">
              <div class="badge">AI-Academic Assistant</div>
              <h2>Smart <span class="brand">Study Topics</span></h2>
                <p>Explore and search topics extracted from your materials</p>
                <p> Click buttons to open summaries or full explanations</p>
            </section>
            """
        )
        with gr.Column():
            search_input = gr.Textbox(
                label="Search topics...",
                placeholder="Type to filter topics...")
            topics_output = gr.HTML()

            search_input.submit(  # pylint: disable=no-member
                fn=search_topics,
                inputs=search_input,
                outputs=topics_output)
            topics_output.value = search_topics("")
