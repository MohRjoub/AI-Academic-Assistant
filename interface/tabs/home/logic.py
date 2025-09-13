"""
Logic module for the Home tab of the AI Academic Assistant.

This module contains functions that handle:
- Processing uploaded files and extracting topics.
- Updating the UI sections dynamically using Gradio.
- Resetting the interface to its initial state.
"""

import time
from interface.tabs.generate_topics.processors import FileProcessor
from interface.tabs.generate_topics.topics import render_topics, save_processor_output, Topic
import gradio as gr
import re

processor = FileProcessor()


def split_topics(text):
    """
    Split the input text into topics based on lines starting with '#'
    Returns a list of tuples: (title, content)
    """
    lines = text.splitlines()
    topics = []
    current_title = None
    current_content = []

    for line in lines:
        if line.startswith("# "):  # detect a new topic
            if current_title:
                topics.append((current_title, "\n".join(current_content)))
            current_title = line[2:].strip()  # remove leading '# '
            current_content = []
        else:
            current_content.append(line)
    if current_title:
        topics.append((current_title, "\n".join(current_content)))

    return topics


def extract_topic_formulas(topic_content):
    """
    Extract LaTeX formulas for a given topic content(enclosed in $...$)
    """
    pattern = r"\$(.*?)\$"  # simple inline formula
    matches = re.findall(pattern, topic_content, re.DOTALL)
    return matches


def render_topics_with_formulas(text_input):
    """  Generate a Markdown string showing LaTeX formulas for each topic in the text.
    Splits the input text into topics (lines starting with '#'), extracts
    formulas from each topic, and formats them with a heading and block math.
    """
    topics = split_topics(text_input)
    output = ""
    for title, content in topics:
        formulas = extract_topic_formulas(content)
        output += f"### Formulas for {title}\n\n"
        for f in formulas:
            output += f"$$ {f} $$\n\n"  # block math
    return output


def process_file(file):
    """Process the uploaded file, extract topics, and yield UI updates."""
    if not file:
        yield [
            gr.update(visible=True),
            gr.update(visible=False),
            gr.update(visible=False),
            ""
        ]

        return

    yield [
        gr.update(visible=False),
        gr.update(visible=True),
        gr.update(visible=False),
        ""
    ]
    time.sleep(2)

    result = processor.process_file(file)

    if "error" in result:
        yield [
            gr.update(visible=True),
            gr.update(visible=False),
            gr.update(visible=False),
            f"# Error: {result['error']}"
        ]
        return

    topics_data = result.get("topics", [])
    topic_objs = [
        Topic(
            title=t.get("content", t.get("title", "Untitled Topic")),
            description=t.get("paragraph", t.get(
                "description", "No description.")),
            summary=t.get("summary", "Summary not available."),
            explain=t.get("explain", "Explanation not available.")
        ) if isinstance(t, dict) else t
        for t in topics_data
    ]

    topics_html_content = render_topics(topic_objs)
    yield [
        gr.update(visible=False),
        gr.update(visible=False),
        gr.update(visible=True),
        topics_html_content
    ]


def reset_interface():
    """Reset the UI sections to their initial state."""
    return [
        gr.update(visible=True),
        gr.update(visible=False),
        gr.update(visible=False),
        gr.update(visible=False),
        ""
    ]


def show_formulas(topic_content=None):
    """
    Display extracted formulas by making the section visible and updating its Markdown content.
    Accepts the topic content (string). If None, returns an empty hidden section.
    This is Gradio-compatible: it returns two outputs for the [column, markdown] components.
    """
    if not topic_content:
        return [gr.update(visible=False), gr.update(value="")]

    formulas = render_topics_with_formulas(topic_content)
    return [gr.update(visible=True), gr.update(value=formulas)]
