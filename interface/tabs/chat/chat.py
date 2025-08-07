import gradio as gr
import os
import random
import json
from .response_templates import fallback_responses

# Load external CSS
style_path = os.path.join(os.path.dirname(__file__), "style.css")
with open(style_path, "r") as f:
    custom_css = f.read()

# Load mock answers from JSON
mock_data_path = os.path.join(os.path.dirname(__file__), "mock_data.json")
with open(mock_data_path, "r") as f:
    mock_answers = json.load(f)

def chatbot_response(user_message, history):
    user_message = user_message.lower().strip()
    reply = mock_answers.get(user_message, random.choice(fallback_responses))
    history = history or []
    history.append((user_message, reply))
    return history, history

def get_chat_tab():
    with gr.Tab("Chat"):
        gr.HTML("<div id='chat-wrap'>")
        gr.Markdown("## Chat Assistant")
        gr.Markdown("Ask me anything related to your learning!")

        chatbot = gr.Chatbot(elem_id="chatbot", show_copy_button=True)
        msg = gr.Textbox(placeholder="Type your message here...", label="")
        state = gr.State([])

        with gr.Row():
            submit_btn = gr.Button("Send", scale=0.7)
            clear_btn = gr.Button("Clear Chat", variant="secondary", elem_id="clear-chat-btn", scale=0.7)

        # Event bindings        
        def handle_chat_submission(user_message, history):
          new_history, new_state = chatbot_response(user_message, history)
          return new_history, new_state, "" 
      
        submit_btn.click(fn=handle_chat_submission, inputs=[msg, state], outputs=[chatbot, state, msg])
        msg.submit(fn=handle_chat_submission, inputs=[msg, state], outputs=[chatbot, state, msg])
        def clear_chat():
            return [], []

        clear_btn.click(clear_chat, [], [chatbot, state])
        gr.HTML("</div>")
