import gradio as gr

topics = [
    {"title": "Topic 1", "desc": "This is a description for topic 1", "url": "https://example.com/topic/1"},
    {"title": "Topic 2", "desc": "This is a description for topic 2", "url": "https://example.com/topic/2"},
    {"title": "Topic 3", "desc": "This is a description for topic 3", "url": "https://example.com/topic/3"},
    {"title": "Topic 4", "desc": "This is a description for topic 4", "url": "https://example.com/topic/4"},
    {"title": "Topic 5", "desc": "This is a description for topic 5", "url": "https://example.com/topic/5"},
    {"title": "Topic 6", "desc": "This is a description for topic 6", "url": "https://example.com/topic/6"},
]

def search_topics(query):
    query_lower = query.lower()
    matching_html = '<div class="cards-container">'
    for topic in topics:
        if query_lower in topic["title"].lower() or query_lower in topic["desc"].lower():
            matching_html += f"""
            <div class="card">
                <h2>{topic["title"]}</h2>
                <p>{topic["desc"]}</p>
                <button class="summary-btn" onclick="window.open('{topic["url"]}', '_blank')">Quick Summary</button>
                <button class="full-btn" onclick="window.open('{topic["url"]}', '_blank')">Full Explanation</button>
            </div>
            """
    matching_html += '</div>'
    return matching_html


def get_topics_tab():
    with gr.TabItem("Topics"):
            gr.Markdown("# Study Topics")
            gr.Markdown("Explore and search topics extracted from your materials. Click buttons to open summaries or full explanations.")

            search_input = gr.Textbox(label="Search topics...", placeholder="Type to filter topics...")
            topics_output = gr.HTML()

            search_input.submit(fn=search_topics, inputs=search_input, outputs=topics_output)
            topics_output.value = search_topics("")

    return None
