"""Chat tab UI and simple mock backend for the assistant."""
import json
import os
import random
import gradio as gr
from interface.tabs.chat.response_templates import fallback_responses

style_path = os.path.join(os.path.dirname(__file__), "style.css")
with open(style_path, "r") as f:
    custom_css = f.read()

# Load mock answers from JSON
mock_data_path = os.path.join(os.path.dirname(__file__), "mock_data.json")
with open(mock_data_path, "r") as f:
    mock_answers = json.load(f)


def chatbot_response(user_message: str, history: list[tuple[str, str]] | None):
    """Return updated chat history using canned answers for now."""
    normalized = (user_message or "").lower().strip()
    reply = mock_answers.get(normalized, random.choice(fallback_responses))
    history = history or []
    history.append((normalized, reply))
    return history, history


def get_chat_tab():
    """Render the Chat tab."""
    with gr.Tab("Chat"):
        gr.HTML("""
            <section class="section-hero chat-hero">
            <div class="badge">AI-Academic Assistant</div>
            <h2><span class="brand">Chat Assistant</span></h2>
            <p>Ask me anything related to your learning journey — I’ll guide, explain, and support you.</p>
            </section>
        """)

        chatbot = gr.Chatbot(elem_id="chatbot", show_copy_button=True)
        msg = gr.Textbox(placeholder="Type your message here...", label="")
        state = gr.State([])

        with gr.Row():
            submit_btn = gr.Button("Send", scale=0.7)
            clear_btn = gr.Button(
                "Clear Chat",
                variant="secondary",
                elem_id="clear-chat-btn",
                scale=0.7)

        # -- Events ----------------------------------------------------
        def handle_chat_submission(user_message, history):
            """Handle a new message, update history, and clear the input."""
            new_history, new_state = chatbot_response(user_message, history)
            return new_history, new_state, ""

        # Gradio methods are added dynamically -> silence no-member on these
        # lines
        submit_btn.click(  # pylint: disable=no-member
            fn=handle_chat_submission, inputs=[
                msg, state], outputs=[chatbot, state, msg]
        )
        msg.submit(  # pylint: disable=no-member
            fn=handle_chat_submission, inputs=[
                msg, state], outputs=[chatbot, state, msg]
        )

        def clear_chat():
            """Reset the chat."""
            return [], []

        clear_btn.click(  # pylint: disable=no-member
            clear_chat, [], [chatbot, state]
        )
        gr.HTML("</div>")
