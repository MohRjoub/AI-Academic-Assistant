# # # # # # # # import os
# # # # # # # # import json
# # # # # # # # import gradio as gr
# # # # # # # # from openai import AzureOpenAI
# # # # # # # # from dotenv import load_dotenv

# # # # # # # # # Load environment variables
# # # # # # # # load_dotenv()

# # # # # # # # # ===============================
# # # # # # # # # OpenAI Creative Explainer Function
# # # # # # # # # ===============================
# # # # # # # # def explain_with_openai(input_json: dict, save_to_file: str = None) -> str:
# # # # # # # #     """
# # # # # # # #     Generate a creative explanation for a technical topic using Azure OpenAI.
# # # # # # # #     """
# # # # # # # #     endpoint = os.getenv("OPENAIENDPOINT_URL")
# # # # # # # #     deployment = os.getenv("DEPLOYMENT_NAME", "gpt-35-turbo")
# # # # # # # #     api_key = os.getenv("AZURE_OPENAI_API_KEY")

# # # # # # # #     client = AzureOpenAI(
# # # # # # # #         azure_endpoint=endpoint,
# # # # # # # #         api_key=api_key,
# # # # # # # #         api_version="2025-01-01-preview",
# # # # # # # #     )

# # # # # # # #     # --- Creative System Prompt ---
# # # # # # # #     system_prompt = (
# # # # # # # #         "You are a **Creative AI Mentor**.\n\n"
# # # # # # # #         "**Roles:**\n"
# # # # # # # #         "- **System**: Defines rules and guides the AI assistant to teach creatively.\n"
# # # # # # # #         "- **User**: Provides the topic input in JSON, including title, description, formulas, and figures.\n"
# # # # # # # #         "- **Assistant**: Generates engaging, story-like, highly visual explanations for the user.\n\n"
# # # # # # # #         "**System Instructions:**\n"
# # # # # # # #         "1. Produce explanations that are creative, easy to understand, and visually rich.\n"
# # # # # # # #         "2. Integrate formulas naturally using LaTeX.\n"
# # # # # # # #         "3. Reference figures with captions and playful notes.\n"
# # # # # # # #         "4. Organize content in **three sections**: Introduction, Detailed Explanation, Summary.\n"
# # # # # # # #         "5. Provide creative learning tips or mini challenges.\n"
# # # # # # # #         "6. Mention if any formulas or figures are missing, in a fun way.\n"
# # # # # # # #         "7. Use metaphors, analogies, storytelling, and humor to enhance engagement.\n\n"
# # # # # # # #         "**User Instructions:**\n"
# # # # # # # #         "Provide a JSON object with the following fields:\n"
# # # # # # # #         "{\n"
# # # # # # # #         '  "content": "<Topic title or subtopic>",\n'
# # # # # # # #         '  "paragraph": "<Detailed paragraph text>",\n'
# # # # # # # #         '  "formulas": [...],\n'
# # # # # # # #         '  "figures": [...]\n'
# # # # # # # #         "}\n\n"
# # # # # # # #         "**Assistant Instructions:**\n"
# # # # # # # #         "Respond to the user input creatively. Include:\n"
# # # # # # # #         "- Headings for each section\n"
# # # # # # # #         "- Inline LaTeX for formulas\n"
# # # # # # # #         "- References to figures with captions\n"
# # # # # # # #         "- A fun tip or mini challenge at the end\n"
# # # # # # # #         "- Story-like examples or analogies\n"
# # # # # # # #     )

# # # # # # # #     user_content = json.dumps(input_json, ensure_ascii=False, indent=2)

# # # # # # # #     messages = [
# # # # # # # #         {"role": "system", "content": system_prompt},
# # # # # # # #         {"role": "user", "content": user_content}
# # # # # # # #     ]

# # # # # # # #     completion = client.chat.completions.create(
# # # # # # # #         model=deployment,
# # # # # # # #         messages=messages,
# # # # # # # #         max_tokens=2000,
# # # # # # # #         temperature=0.85,  # Creative
# # # # # # # #         top_p=0.95,
# # # # # # # #         frequency_penalty=0,
# # # # # # # #         presence_penalty=0,
# # # # # # # #         stream=False
# # # # # # # #     )

# # # # # # # #     explanation = completion.choices[0].message.content

# # # # # # # #     # Save to file if specified
# # # # # # # #     if save_to_file:
# # # # # # # #         with open(save_to_file, "w", encoding="utf-8") as f:
# # # # # # # #             f.write(explanation)

# # # # # # # #     return explanation

# # # # # # # # # ===============================
# # # # # # # # # Gradio Creative UI
# # # # # # # # # ===============================
# # # # # # # # def launch_creative_ui():
# # # # # # # #     with gr.Blocks(title="🌟 Creative Topic Explainer") as demo:
# # # # # # # #         gr.Markdown("## Welcome to the **Creative AI Mentor**!")
# # # # # # # #         gr.Markdown(
# # # # # # # #             "Upload your topics JSON, select a topic, and get a **story-like explanation** with formulas, images, and creative tips!"
# # # # # # # #         )

# # # # # # # #         # File upload
# # # # # # # #         file_input = gr.File(label="Upload topics JSON", file_types=[".json"])
# # # # # # # #         topic_dropdown = gr.Dropdown(choices=[], label="Select Topic")
# # # # # # # #         explanation_md = gr.Markdown("", label="AI Mentor Explanation")
# # # # # # # #         image_gallery = gr.Gallery(label="Figures and Visuals", columns=3, height=300)
# # # # # # # #         state = gr.State({"topics": [], "labels": []})

# # # # # # # #         # Handle file upload
# # # # # # # #         def on_upload(file):
# # # # # # # #             if not file:
# # # # # # # #                 return gr.update(choices=[]), "", [], {"topics": [], "labels": []}
# # # # # # # #             try:
# # # # # # # #                 with open(file.name, "r", encoding="utf-8") as f:
# # # # # # # #                     topics_json = json.load(f)
# # # # # # # #                 topics = topics_json.get("topics", [])
# # # # # # # #                 labels = [t.get("title") or t.get("content") or f"Topic {i+1}" for i, t in enumerate(topics)]
# # # # # # # #                 return gr.update(choices=labels, value=labels[0] if labels else None), "", [], {"topics": topics, "labels": labels}
# # # # # # # #             except Exception as e:
# # # # # # # #                 return gr.update(choices=[]), f"Error loading file: {e}", [], {"topics": [], "labels": []}

# # # # # # # #         # Handle topic selection
# # # # # # # #         def on_select(label, state):
# # # # # # # #             topics = state.get("topics", [])
# # # # # # # #             labels = state.get("labels", [])
# # # # # # # #             if not topics:
# # # # # # # #                 return "No topic selected.", []
# # # # # # # #             idx = labels.index(label)
# # # # # # # #             topic = topics[idx]
# # # # # # # #             input_json = {
# # # # # # # #                 "content": topic.get("title") or topic.get("content"),
# # # # # # # #                 "paragraph": topic.get("description") or topic.get("paragraph"),
# # # # # # # #                 "formulas": topic.get("formulas", []),
# # # # # # # #                 "figures": topic.get("resolved_figures", [])
# # # # # # # #             }
# # # # # # # #             explanation = explain_with_openai(input_json, save_to_file=f"{topic.get('title','topic')}.txt")
# # # # # # # #             imgs = [(f.get("stored_path"), f.get("caption") or f.get("figure_id")) for f in topic.get("resolved_figures", []) if f.get("stored_path")]
# # # # # # # #             return explanation, imgs

# # # # # # # #         file_input.change(on_upload, inputs=file_input, outputs=[topic_dropdown, explanation_md, image_gallery, state])
# # # # # # # #         topic_dropdown.change(on_select, inputs=[topic_dropdown, state], outputs=[explanation_md, image_gallery])

# # # # # # # #     demo.launch()

# # # # # # # # # ===============================
# # # # # # # # # Run App
# # # # # # # # # ===============================
# # # # # # # # if __name__ == "__main__":
# # # # # # # #     launch_creative_ui()
# # # # # # # import os
# # # # # # # import json
# # # # # # # import gradio as gr
# # # # # # # from openai import AzureOpenAI
# # # # # # # from dotenv import load_dotenv

# # # # # # # # Load environment variables
# # # # # # # load_dotenv()

# # # # # # # # ===============================
# # # # # # # # OpenAI Creative Explainer Function
# # # # # # # # ===============================
# # # # # # # def explain_with_openai(input_json: dict, save_to_file: str = None) -> str:
# # # # # # #     """
# # # # # # #     Generate a creative, story-like explanation for a topic using Azure OpenAI.
# # # # # # #     """
# # # # # # #     endpoint = os.getenv("OPENAIENDPOINT_URL")
# # # # # # #     deployment = os.getenv("DEPLOYMENT_NAME", "gpt-35-turbo")
# # # # # # #     api_key = os.getenv("AZURE_OPENAI_API_KEY")

# # # # # # #     client = AzureOpenAI(
# # # # # # #         azure_endpoint=endpoint,
# # # # # # #         api_key=api_key,
# # # # # # #         api_version="2025-01-01-preview",
# # # # # # #     )

# # # # # # #     # ---- Role-based small prompts ----
# # # # # # #     system_prompt = (
# # # # # # #         "**System Role:**\n"
# # # # # # #         "- You are a Creative AI Mentor.\n"
# # # # # # #         "- Guide the assistant to produce story-like, visually rich, and engaging explanations.\n"
# # # # # # #         "- Organize content in Introduction, Detailed Explanation, Summary.\n"
# # # # # # #         "- Add metaphors, examples, humor, and mini-challenges for learning.\n"
# # # # # # #         "- Mention missing formulas or figures playfully.\n"
# # # # # # #     )

# # # # # # #     user_prompt = (
# # # # # # #         "**User Role:**\n"
# # # # # # #         "Here is the topic input in JSON format:\n"
# # # # # # #         f"{json.dumps(input_json, ensure_ascii=False, indent=2)}\n"
# # # # # # #     )

# # # # # # #     assistant_prompt = (
# # # # # # #         "**Assistant Role:**\n"
# # # # # # #         "- Transform the input into a story-like explanation.\n"
# # # # # # #         "- Include formulas in LaTeX.\n"
# # # # # # #         "- Structure output in three sections: Introduction, Detailed Explanation, Summary.\n"
# # # # # # #         "- End with a creative tip or mini-challenge.\n"
# # # # # # #         "- Keep tone friendly, engaging, and easy to understand.\n"
# # # # # # #     )

# # # # # # #     messages = [
# # # # # # #         {"role": "system", "content": system_prompt},
# # # # # # #         {"role": "user", "content": user_prompt},
# # # # # # #         {"role": "assistant", "content": assistant_prompt}
# # # # # # #     ]

# # # # # # #     completion = client.chat.completions.create(
# # # # # # #         model=deployment,
# # # # # # #         messages=messages,
# # # # # # #         max_tokens=2000,
# # # # # # #         temperature=0.85,
# # # # # # #         top_p=0.95
# # # # # # #     )

# # # # # # #     explanation = completion.choices[0].message.content

# # # # # # #     # Save to file if specified
# # # # # # #     if save_to_file:
# # # # # # #         with open(save_to_file, "w", encoding="utf-8") as f:
# # # # # # #             f.write(explanation)

# # # # # # #     return explanation

# # # # # # # # ===============================
# # # # # # # # CSS for creative interface
# # # # # # # # ===============================
# # # # # # # css = """
# # # # # # # body { background-color: #FFF7F0; font-family: 'Arial', sans-serif; }
# # # # # # # h1 { color: #FF6F61; text-align: center; }
# # # # # # # p { text-align: center; color: #333; font-size: 16px; }
# # # # # # # .gr-block { margin-bottom: 20px; }
# # # # # # # #explanation_md { 
# # # # # # #     background-color: #FFF3E0; 
# # # # # # #     padding: 20px; 
# # # # # # #     border-radius: 15px; 
# # # # # # #     box-shadow: 0 4px 15px rgba(0,0,0,0.1); 
# # # # # # #     color: #333; 
# # # # # # #     font-size: 16px; 
# # # # # # #     line-height: 1.6; 
# # # # # # # }
# # # # # # # """

# # # # # # # # ===============================
# # # # # # # # Launch Gradio UI
# # # # # # # # ===============================
# # # # # # # def launch_creative_ui():
# # # # # # #     with gr.Blocks(title="🌟 Creative AI Mentor", css=css) as demo:
# # # # # # #         # Header
# # # # # # #         gr.Markdown("<h1>🌟 Creative AI Mentor 🌟</h1>")
# # # # # # #         gr.Markdown(
# # # # # # #             "<p>Upload your topics JSON, select a topic, and get <b>story-like, creative explanations</b> "
# # # # # # #             "with formulas and tips!</p>"
# # # # # # #         )

# # # # # # #         # Upload + topic selection
# # # # # # #         with gr.Row():
# # # # # # #             file_input = gr.File(label="Upload Topics JSON", file_types=[".json"])
# # # # # # #             topic_dropdown = gr.Dropdown(choices=[], label="Select Topic", interactive=True)

# # # # # # #         # Explanation card
# # # # # # #         explanation_md = gr.Markdown("", label="AI Mentor Explanation", elem_id="explanation_md")

# # # # # # #         state = gr.State({"topics": [], "labels": []})

# # # # # # #         # --- Handle file upload ---
# # # # # # #         def on_upload(file):
# # # # # # #             if not file:
# # # # # # #                 return gr.update(choices=[]), "", {"topics": [], "labels": []}

# # # # # # #             try:
# # # # # # #                 # File-like object
# # # # # # #                 if hasattr(file, "read"):
# # # # # # #                     file.seek(0)
# # # # # # #                     topics_json = json.load(file)
# # # # # # #                 # String path (local testing)
# # # # # # #                 else:
# # # # # # #                     with open(file, "r", encoding="utf-8") as f:
# # # # # # #                         topics_json = json.load(f)

# # # # # # #                 # Determine topics list
# # # # # # #                 if isinstance(topics_json, dict) and "topics" in topics_json:
# # # # # # #                     topics = topics_json["topics"]
# # # # # # #                 elif isinstance(topics_json, list):
# # # # # # #                     topics = topics_json
# # # # # # #                 else:
# # # # # # #                     return gr.update(choices=[]), "Invalid JSON structure.", {"topics": [], "labels": []}

# # # # # # #                 # Ensure each topic is a dict
# # # # # # #                 topics = [t if isinstance(t, dict) else {} for t in topics]

# # # # # # #                 labels = [t.get("title") or t.get("content") or f"Topic {i+1}" for i, t in enumerate(topics)]
# # # # # # #                 return gr.update(choices=labels, value=labels[0] if labels else None), "", {"topics": topics, "labels": labels}

# # # # # # #             except Exception as e:
# # # # # # #                 return gr.update(choices=[]), f"Error loading file: {e}", {"topics": [], "labels": []}

# # # # # # #         # --- Handle topic selection ---
# # # # # # #         def on_select(label, state):
# # # # # # #             topics = state.get("topics", [])
# # # # # # #             labels = state.get("labels", [])
# # # # # # #             if not topics:
# # # # # # #                 return "No topic selected.", state
# # # # # # #             idx = labels.index(label)
# # # # # # #             topic = topics[idx]
# # # # # # #             input_json = {
# # # # # # #                 "content": topic.get("title") or topic.get("content"),
# # # # # # #                 "paragraph": topic.get("description") or topic.get("paragraph"),
# # # # # # #                 "formulas": topic.get("formulas", []),
# # # # # # #                 "figures": topic.get("resolved_figures", [])
# # # # # # #             }
# # # # # # #             explanation = explain_with_openai(input_json, save_to_file=f"{topic.get('title','topic')}.txt")
# # # # # # #             return explanation, state

# # # # # # #         # --- Events ---
# # # # # # #         file_input.change(on_upload, inputs=file_input, outputs=[topic_dropdown, explanation_md, state])
# # # # # # #         topic_dropdown.change(on_select, inputs=[topic_dropdown, state], outputs=[explanation_md, state])

# # # # # # #     demo.launch()

# # # # # # # # ===============================
# # # # # # # # Run App
# # # # # # # # ===============================
# # # # # # # if __name__ == "__main__":
# # # # # # #     launch_creative_ui()
# # # # # # import os
# # # # # # import json
# # # # # # import gradio as gr
# # # # # # import markdown  # pip install markdown
# # # # # # from openai import AzureOpenAI
# # # # # # from dotenv import load_dotenv
# # # # # # import uuid

# # # # # # # Load environment variables
# # # # # # load_dotenv()

# # # # # # # ===============================
# # # # # # # OpenAI Creative Explainer Function
# # # # # # # ===============================
# # # # # # def explain_with_openai(input_json: dict, save_to_file: str = None) -> str:
# # # # # #     """
# # # # # #     Generate a creative, story-like explanation for a topic using Azure OpenAI.
# # # # # #     """
# # # # # #     endpoint = os.getenv("OPENAIENDPOINT_URL")
# # # # # #     deployment = os.getenv("DEPLOYMENT_NAME", "gpt-35-turbo")
# # # # # #     api_key = os.getenv("AZURE_OPENAI_API_KEY")

# # # # # #     client = AzureOpenAI(
# # # # # #         azure_endpoint=endpoint,
# # # # # #         api_key=api_key,
# # # # # #         api_version="2025-01-01-preview",
# # # # # #     )

# # # # # #     system_prompt = (
# # # # # #         "You are a Creative AI Mentor. "
# # # # # #         "Explain topics in a story-like, engaging, and visual way. "
# # # # # #         "Use Markdown with headings, bold, and lists. "
# # # # # #         "Always embed formulas in LaTeX ($...$ inline, $$...$$ display). "
# # # # # #         "Organize content into Introduction, Detailed Explanation, and Summary. "
# # # # # #         "Add humor, metaphors, and a mini-challenge."
# # # # # #     )

# # # # # #     user_prompt = (
# # # # # #         "Here is the topic input in JSON format:\n"
# # # # # #         f"{json.dumps(input_json, ensure_ascii=False, indent=2)}"
# # # # # #     )

# # # # # #     messages = [
# # # # # #         {"role": "system", "content": system_prompt},
# # # # # #         {"role": "user", "content": user_prompt}
# # # # # #     ]

# # # # # #     completion = client.chat.completions.create(
# # # # # #         model=deployment,
# # # # # #         messages=messages,
# # # # # #         max_tokens=2000,
# # # # # #         temperature=0.85,
# # # # # #         top_p=0.95
# # # # # #     )

# # # # # #     explanation = completion.choices[0].message.content

# # # # # #     if save_to_file:
# # # # # #         with open(save_to_file, "w", encoding="utf-8") as f:
# # # # # #             f.write(explanation)

# # # # # #     return explanation

# # # # # # # ===============================
# # # # # # # Markdown → HTML + MathJax
# # # # # # # ===============================
# # # # # # def markdown_to_html(md_text: str) -> str:
# # # # # #     container_id = f"mjx-{uuid.uuid4().hex}"
# # # # # #     html_content = markdown.markdown(md_text, extensions=["fenced_code", "tables"])
# # # # # #     mathjax_html = f"""
# # # # # #     <div id="{container_id}">
# # # # # #         {html_content}
# # # # # #     </div>
# # # # # #     <script type="text/javascript" async
# # # # # #       src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js">
# # # # # #     </script>
# # # # # #     <script>
# # # # # #       MathJax.typesetPromise([document.getElementById("{container_id}")]).catch(console.error);
# # # # # #     </script>
# # # # # #     <style>
# # # # # #       body {{
# # # # # #         background-color: #FFF7F0;
# # # # # #         font-family: Arial, sans-serif;
# # # # # #         line-height: 1.6;
# # # # # #       }}
# # # # # #       h1, h2, h3 {{
# # # # # #         color: #FF6F61;
# # # # # #         margin-top: 1em;
# # # # # #       }}
# # # # # #       .mjx-chtml {{
# # # # # #         font-size: 1.2em !important;
# # # # # #         line-height: 1.4 !important;
# # # # # #       }}
# # # # # #       .MathJax_Display {{
# # # # # #         margin: 1em 0;
# # # # # #         text-align: center !important;
# # # # # #         font-size: 1.4em !important;
# # # # # #       }}
# # # # # #     </style>
# # # # # #     """
# # # # # #     return mathjax_html

# # # # # # # ===============================
# # # # # # # Launch Gradio UI
# # # # # # # ===============================
# # # # # # def launch_creative_ui():
# # # # # #     with gr.Blocks(title="🌟 Creative AI Mentor") as demo:
# # # # # #         gr.HTML("<h1>🌟 Creative AI Mentor 🌟</h1>")
# # # # # #         gr.HTML(
# # # # # #             "<p>Upload your topics JSON, select a topic, and get "
# # # # # #             "<b>story-like, creative explanations</b> with formulas and tips!</p>"
# # # # # #         )

# # # # # #         with gr.Row():
# # # # # #             file_input = gr.File(label="Upload Topics JSON", file_types=[".json"])
# # # # # #             topic_dropdown = gr.Dropdown(choices=[], label="Select Topic", interactive=True)

# # # # # #         explanation_html = gr.HTML("", label="AI Mentor Explanation")

# # # # # #         state = gr.State({"topics": [], "labels": []})

# # # # # #         # --- File upload ---
# # # # # #         def on_upload(file):
# # # # # #             if not file:
# # # # # #                 return gr.update(choices=[]), "", {"topics": [], "labels": []}
# # # # # #             try:
# # # # # #                 if hasattr(file, "read"):
# # # # # #                     file.seek(0)
# # # # # #                     topics_json = json.load(file)
# # # # # #                 else:
# # # # # #                     with open(file, "r", encoding="utf-8") as f:
# # # # # #                         topics_json = json.load(f)

# # # # # #                 if isinstance(topics_json, dict) and "topics" in topics_json:
# # # # # #                     topics = topics_json["topics"]["topics"]
# # # # # #                 elif isinstance(topics_json, list):
# # # # # #                     topics = topics_json
# # # # # #                 else:
# # # # # #                     return gr.update(choices=[]), "Invalid JSON structure.", {"topics": [], "labels": []}

# # # # # #                 topics = [t if isinstance(t, dict) else {} for t in topics]
# # # # # #                 labels = [t.get("title") or t.get("content") or f"Topic {i+1}" for i, t in enumerate(topics)]

# # # # # #                 return gr.update(choices=labels, value=labels[0] if labels else None), "", {"topics": topics, "labels": labels}
# # # # # #             except Exception as e:
# # # # # #                 return gr.update(choices=[]), f"Error: {e}", {"topics": [], "labels": []}

# # # # # #         # --- Topic selection ---
# # # # # #         def on_select(label, state):
# # # # # #             topics = state.get("topics", [])
# # # # # #             labels = state.get("labels", [])
# # # # # #             if not topics:
# # # # # #                 return "No topic selected.", state
# # # # # #             idx = labels.index(label)
# # # # # #             topic = topics[idx]

# # # # # #             input_json = {
# # # # # #                 "content": topic.get("title") or topic.get("content"),
# # # # # #                 "paragraph": topic.get("description") or topic.get("paragraph"),
# # # # # #                 "formulas": topic.get("formulas", []),
# # # # # #                 "figures": topic.get("resolved_figures", [])
# # # # # #             }

# # # # # #             explanation_md = explain_with_openai(input_json, save_to_file=f"{topic.get('title','topic')}.txt")
# # # # # #             explanation_html = markdown_to_html(explanation_md)
# # # # # #             return explanation_html, state

# # # # # #         file_input.change(on_upload, inputs=file_input, outputs=[topic_dropdown, explanation_html, state])
# # # # # #         topic_dropdown.change(on_select, inputs=[topic_dropdown, state], outputs=[explanation_html, state])

# # # # # #     demo.launch()

# # # # # # # ===============================
# # # # # # # Run
# # # # # # # ===============================
# # # # # # if __name__ == "__main__":
# # # # # #     launch_creative_ui()
# # # # # import os
# # # # # import json
# # # # # import gradio as gr
# # # # # import markdown
# # # # # from openai import AzureOpenAI
# # # # # from dotenv import load_dotenv
# # # # # import uuid
# # # # # import re

# # # # # # Load environment variables
# # # # # load_dotenv()

# # # # # # Create folder to save OpenAI outputs
# # # # # OUTPUT_FOLDER = "openai_outputs"
# # # # # os.makedirs(OUTPUT_FOLDER, exist_ok=True)

# # # # # # ===============================
# # # # # # OpenAI Creative Explainer Function
# # # # # # ===============================
# # # # # def explain_with_openai(input_json: dict, save_to_file: str = None) -> str:
# # # # #     endpoint = os.getenv("OPENAIENDPOINT_URL")
# # # # #     deployment = os.getenv("DEPLOYMENT_NAME", "gpt-35-turbo")
# # # # #     api_key = os.getenv("AZURE_OPENAI_API_KEY")

# # # # #     client = AzureOpenAI(
# # # # #         azure_endpoint=endpoint,
# # # # #         api_key=api_key,
# # # # #         api_version="2025-01-01-preview",
# # # # #     )

# # # # #     system_prompt = (
# # # # #         "You are a Creative AI Mentor. "
# # # # #         "Explain topics in a story-like, engaging, and visual way. "
# # # # #         "Use Markdown with headings, bold, lists, and LaTeX formulas. "
# # # # #         "Embed formulas correctly using $...$ for inline math and $$...$$ for display math. "
# # # # #         "Organize content into **Introduction**, **Detailed Explanation**, and **Summary**. "
# # # # #         "Add humor, metaphors, and a mini-challenge."
# # # # #     )

# # # # #     user_prompt = (
# # # # #         "Here is the topic input in JSON format:\n"
# # # # #         f"{json.dumps(input_json, ensure_ascii=False, indent=2)}\n\n"
# # # # #         "Make the explanation clear, visually appealing, and include all formulas using LaTeX."
# # # # #     )

# # # # #     messages = [
# # # # #         {"role": "system", "content": system_prompt},
# # # # #         {"role": "user", "content": user_prompt}
# # # # #     ]

# # # # #     completion = client.chat.completions.create(
# # # # #         model=deployment,
# # # # #         messages=messages,
# # # # #         max_tokens=2000,
# # # # #         temperature=0.85,
# # # # #         top_p=0.95
# # # # #     )

# # # # #     explanation = completion.choices[0].message.content

# # # # #     if save_to_file:
# # # # #         path = os.path.join(OUTPUT_FOLDER, save_to_file)
# # # # #         with open(path, "w", encoding="utf-8") as f:
# # # # #             f.write(explanation)

# # # # #     return explanation

# # # # # # ===============================
# # # # # # Markdown → HTML + MathJax
# # # # # # ===============================
# # # # # def markdown_to_html(md_text: str) -> str:
# # # # #     container_id = f"mjx-{uuid.uuid4().hex}"
# # # # #     html_content = markdown.markdown(md_text, extensions=["fenced_code", "tables"])
# # # # #     html = f"""
# # # # #     <div id="{container_id}">
# # # # #         {html_content}
# # # # #     </div>
# # # # #     <script type="text/javascript" async
# # # # #       src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js">
# # # # #     </script>
# # # # #     <script>
# # # # #       MathJax.typesetPromise([document.getElementById("{container_id}")]).catch(console.error);
# # # # #     </script>
# # # # #     <style>
# # # # #       body {{
# # # # #         background-color: #FFF7F0;
# # # # #         font-family: Arial, sans-serif;
# # # # #         line-height: 1.6;
# # # # #       }}
# # # # #       h1, h2, h3 {{
# # # # #         color: #FF6F61;
# # # # #         margin-top: 1em;
# # # # #       }}
# # # # #       .mjx-chtml {{
# # # # #         font-size: 1.2em !important;
# # # # #         line-height: 1.4 !important;
# # # # #       }}
# # # # #       .MathJax_Display {{
# # # # #         margin: 1em 0;
# # # # #         text-align: center !important;
# # # # #         font-size: 1.4em !important;
# # # # #       }}
# # # # #     </style>
# # # # #     """
# # # # #     return html

# # # # # # ===============================
# # # # # # Extract formulas from Markdown
# # # # # # ===============================
# # # # # def extract_formulas(md_text: str) -> str:
# # # # #     formulas = re.findall(r"(\$\$.*?\$\$|\$.*?\$)", md_text, flags=re.DOTALL)
# # # # #     if not formulas:
# # # # #         return ""
# # # # #     return "\n".join(formulas)

# # # # # # ===============================
# # # # # # Render formulas as HTML
# # # # # # ===============================
# # # # # def formulas_to_html(formulas_md: str) -> str:
# # # # #     if not formulas_md.strip():
# # # # #         return "<p>No formulas found.</p>"

# # # # #     container_id = f"mjx-{uuid.uuid4().hex}"
# # # # #     formulas_html_content = ""
# # # # #     for line in formulas_md.split("\n"):
# # # # #         line = line.strip()
# # # # #         if not line:
# # # # #             continue
# # # # #         # Ensure display math
# # # # #         if line.startswith("$") and line.endswith("$"):
# # # # #             line = line.replace("$", "")
# # # # #             formulas_html_content += f"<div>$$ {line} $$</div>\n"
# # # # #         else:
# # # # #             formulas_html_content += f"<div>{line}</div>\n"

# # # # #     html = f"""
# # # # #     <div id="{container_id}">
# # # # #         {formulas_html_content}
# # # # #     </div>
# # # # #     <script type="text/javascript" async
# # # # #       src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js">
# # # # #     </script>
# # # # #     <script>
# # # # #       MathJax.typesetPromise([document.getElementById("{container_id}")]).catch(console.error);
# # # # #     </script>
# # # # #     <style>
# # # # #       div {{
# # # # #         margin: 0.5em 0;
# # # # #         font-size: 1.3em;
# # # # #         text-align: center;
# # # # #       }}
# # # # #     </style>
# # # # #     """
# # # # #     return html

# # # # # # ===============================
# # # # # # Gradio UI
# # # # # # ===============================
# # # # # def launch_creative_ui():
# # # # #     with gr.Blocks(title="🌟 Creative AI Mentor") as demo:
# # # # #         gr.HTML("<h1>🌟 Creative AI Mentor 🌟</h1>")
# # # # #         gr.HTML("<p>Upload your topics JSON and get <b>story-like explanations</b> with rendered formulas!</p>")

# # # # #         with gr.Row():
# # # # #             file_input = gr.File(label="Upload Topics JSON", file_types=[".json"])
# # # # #             topic_dropdown = gr.Dropdown(choices=[], label="Select Topic", interactive=True)

# # # # #         explanation_html = gr.HTML("", label="AI Mentor Explanation")
# # # # #         formulas_html = gr.HTML("", label="All Formulas")
# # # # #         loading_text = gr.Label("", value="", visible=True)

# # # # #         state = gr.State({"topics": [], "labels": []})

# # # # #         # --- File upload ---
# # # # #         def on_upload(file):
# # # # #             loading_text.value = "📥 Uploading and parsing JSON..."
# # # # #             if not file:
# # # # #                 return gr.update(choices=[]), "", "", {"topics": [], "labels": []}
# # # # #             try:
# # # # #                 if hasattr(file, "read"):
# # # # #                     file.seek(0)
# # # # #                     topics_json = json.load(file)
# # # # #                 else:
# # # # #                     with open(file, "r", encoding="utf-8") as f:
# # # # #                         topics_json = json.load(f)

# # # # #                 if isinstance(topics_json, dict) and "topics" in topics_json:
# # # # #                     topics = topics_json["topics"]["topics"]
# # # # #                 elif isinstance(topics_json, list):
# # # # #                     topics = topics_json
# # # # #                 else:
# # # # #                     return gr.update(choices=[]), "Invalid JSON structure.", "", "", {"topics": [], "labels": []}

# # # # #                 topics = [t if isinstance(t, dict) else {} for t in topics]
# # # # #                 labels = [t.get("title") or t.get("content") or f"Topic {i+1}" for i, t in enumerate(topics)]
# # # # #                 return gr.update(choices=labels, value=labels[0] if labels else None), "", "", {"topics": topics, "labels": labels}
# # # # #             except Exception as e:
# # # # #                 return gr.update(choices=[]), f"Error: {e}", "", "", {"topics": [], "labels": []}

# # # # #         # --- Topic selection ---
# # # # #         def on_select(label, state):
# # # # #             loading_text.value = "⏳ Generating explanation..."
# # # # #             topics = state.get("topics", [])
# # # # #             labels = state.get("labels", [])
# # # # #             if not topics:
# # # # #                 return "No topic selected.", "", state
# # # # #             idx = labels.index(label)
# # # # #             topic = topics[idx]

# # # # #             input_json = {
# # # # #                 "content": topic.get("title") or topic.get("content"),
# # # # #                 "paragraph": topic.get("description") or topic.get("paragraph"),
# # # # #                 "formulas": topic.get("formulas", []),
# # # # #                 "figures": topic.get("resolved_figures", [])
# # # # #             }

# # # # #             output_file = f"{topic.get('title','topic')}.txt"
# # # # #             explanation_md = explain_with_openai(input_json, save_to_file=output_file)
# # # # #             explanation_html_content = markdown_to_html(explanation_md)
# # # # #             formulas_md = extract_formulas(explanation_md)
# # # # #             formulas_html_content = formulas_to_html(formulas_md)
# # # # #             loading_text.value = ""
# # # # #             return explanation_html_content, formulas_html_content, state

# # # # #         file_input.change(on_upload, inputs=file_input, outputs=[topic_dropdown, explanation_html, formulas_html, state])
# # # # #         topic_dropdown.change(on_select, inputs=[topic_dropdown, state], outputs=[explanation_html, formulas_html, state])

# # # # #     demo.launch()

# # # # # # ===============================
# # # # # # Run
# # # # # # ===============================
# # # # # if __name__ == "__main__":
# # # # #     launch_creative_ui()
# # # # import gradio as gr

# # # # # Function to render the LaTeX formula
# # # # def render_formula(formula_input):
# # # #     # Wrap in $$ for display math mode
# # # #     return f"$$ {formula_input} $$"

# # # # with gr.Blocks() as demo:
# # # #     gr.Markdown("### Dynamic LaTeX Formula Renderer")
# # # #     gr.Markdown("Type your LaTeX formula below and see it rendered instantly:")

# # # #     # Input textbox for formula
# # # #     formula_box = gr.Textbox(label="Enter LaTeX formula", placeholder=r"\phi_{\mathrm{adv}}: (\mathcal{M}_t, c_t, \mathcal{C}) \rightarrow \mathcal{S}_{\mathrm{adv}}")
    
# # # #     # Output Markdown for rendered formula
# # # #     formula_render = gr.Markdown()

# # # #     # Connect input -> function -> output
# # # #     formula_box.change(render_formula, inputs=formula_box, outputs=formula_render)

# # # # demo.launch()
# # # import gradio as gr
# # # import re

# # # # Example function to process each formula
# # # def process_formula(formula):
# # #     # You can replace this with any function; here we just wrap it in a display format
# # #     return f"Processed: $$ {formula} $$"

# # # def extract_and_process(text_input):
# # #     # Regex to match both inline $...$ and display $$...$$ formulas
# # #     pattern = r"\$\$(.*?)\$\$|\$(.*?)\$"
# # #     matches = re.findall(pattern, text_input, re.DOTALL)

# # #     # Extract matched formulas, ignoring empty groups
# # #     formulas = [m[0] if m[0] else m[1] for m in matches]

# # #     # Apply the function to each formula
# # #     processed = [process_formula(f) for f in formulas]

# # #     # Return as a Markdown list
# # #     if processed:
# # #         return "\n".join([f"{i+1}. {f}" for i, f in enumerate(processed)])
# # #     else:
# # #         return "No formulas found in the text."

# # # # Example placeholder text
# # # placeholder_text = """
# # # The Advisor processes the current training state using the input processing function 
# # # $\phi_{\mathrm{adv}}: \left(\mathcal{M}_t, c_t, \mathcal{C}\right) \rightarrow \mathcal{S}_{\mathrm{adv}}$, 
# # # and then the decision function $A_{\mathrm{adv}}: \mathcal{S}_{\mathrm{adv}} \rightarrow \Delta c_t$ generates configuration modifications.
# # # """

# # # with gr.Blocks() as demo:
# # #     gr.Markdown("### Extract and Process LaTeX Formulas")
# # #     gr.Markdown("Paste your text below. All LaTeX formulas will be extracted, processed, and displayed in a list:")
    
# # #     text_input = gr.Textbox(label="Input Text", placeholder=placeholder_text, lines=15)
# # #     formula_list = gr.Markdown()
    
# # #     text_input.change(extract_and_process, inputs=text_input, outputs=formula_list)

# # # demo.launch()
# import gradio as gr
# import re

# # Example function to process each formula
# def process_formula(formula):
#     # You can replace this with any function
#     return f"**Processed:** $$ {formula} $$"

# def process_text_with_formulas(text_input):
#     # Regex to match both display $$...$$ and inline $...$ formulas
#     pattern = r"\$\$(.*?)\$\$|\$(.*?)\$"
    
#     def replacer(match):
#         # Extract the matched formula
#         formula = match.group(1) if match.group(1) else match.group(2)
#         # Process the formula
#         return process_formula(formula)
    
#     # Replace all formulas in the text with processed ones
#     processed_text = re.sub(pattern, replacer, text_input, flags=re.DOTALL)
#     return processed_text

# # Example placeholder text
# placeholder_text = """
# The Advisor processes the current training state using the input processing function 
# $\phi_{\mathrm{adv}}: \left(\mathcal{M}_t, c_t, \mathcal{C}\right) \rightarrow \mathcal{S}_{\mathrm{adv}}$, 
# and then the decision function $A_{\mathrm{adv}}: \mathcal{S}_{\mathrm{adv}} \rightarrow \Delta c_t$ generates configuration modifications.
# """

# with gr.Blocks() as demo:
#     gr.Markdown("### Dynamic Paragraph Formula Processor")
#     gr.Markdown("Paste your text below. All LaTeX formulas will be processed inside the paragraph:")
    
#     text_input = gr.Textbox(label="Input Text", placeholder=placeholder_text, lines=15)
#     processed_paragraph = gr.Markdown()
    
#     text_input.change(process_text_with_formulas, inputs=text_input, outputs=processed_paragraph)

# demo.launch()

import os
import json
import gradio as gr
import re
from openai import AzureOpenAI
from dotenv import load_dotenv

# Load environment variables
load_dotenv()

# ===============================
# OpenAI Creative Explainer Function
# ===============================
def explain_with_openai(input_json: dict, save_to_file: str = None) -> str:
    """
    Generate a creative, story-like explanation for a topic using Azure OpenAI.
    Formulas will be listed at the end with a short explanation.
    """
    endpoint = os.getenv("OPENAIENDPOINT_URL")
    deployment = os.getenv("DEPLOYMENT_NAME", "gpt-35-turbo")
    api_key = os.getenv("AZURE_OPENAI_API_KEY")

    client = AzureOpenAI(
        azure_endpoint=endpoint,
        api_key=api_key,
        api_version="2025-01-01-preview",
    )

    system_prompt = (
        "You are a Creative AI Mentor. "
        "Explain topics in a story-like, engaging, and visual way. "
        "Use Markdown with headings, bold, and lists. "
        "Organize content into Introduction, Detailed Explanation, and Summary. "
        "Embed formulas in LaTeX ($...$ inline, $$...$$ display). "
        "At the END of your explanation, create a section **Formulas and Short Explanations**, "
        "where you list ALL formulas used in the text, each on a separate line, "
        "with a 1-2 sentence description of what the formula represents. "
        "Use simple, concise language for each formula explanation. "
        "Add humor, metaphors, and a mini-challenge if appropriate."
    )

    user_prompt = (
        "Here is the topic input in JSON format:\n"
        f"{json.dumps(input_json, ensure_ascii=False, indent=2)}"
    )

    messages = [
        {"role": "system", "content": system_prompt},
        {"role": "user", "content": user_prompt}
    ]

    completion = client.chat.completions.create(
        model=deployment,
        messages=messages,
        max_tokens=2000,
        temperature=0.85,
        top_p=0.95
    )

    explanation = completion.choices[0].message.content

    # Save output
    if save_to_file:
        os.makedirs("openai_outputs", exist_ok=True)
        with open(os.path.join("openai_outputs", save_to_file), "w", encoding="utf-8") as f:
            f.write(explanation)

    return explanation

# ===============================
# LaTeX Cleaning Functions
# ===============================
def clean_latex_formula(latex_formula):
    # Replace common LaTeX commands with readable symbols
    formula = latex_formula

    greek_map = {
        r'\\phi': 'φ',
        r'\\Delta': 'Δ',
        r'\\mathcal': '',
        r'\\mathrm': '',
        r'\\left': '',
        r'\\right': '',
        r'\\': '',  # remove any remaining \
    }
    for k, v in greek_map.items():
        formula = re.sub(k, v, formula)

    # Remove curly braces and extra spaces
    formula = re.sub(r'[\{\}]', '', formula)
    formula = re.sub(r'\s+', ' ', formula).strip()

    return formula

def extract_and_clean_formulas(text):
    # Match both $$...$$ and $...$
    pattern = r'\$\$(.*?)\$\$|\$(.*?)\$'
    matches = re.findall(pattern, text, flags=re.DOTALL)
    formulas = [m[0] if m[0] else m[1] for m in matches]

    # Clean formulas
    cleaned = [clean_latex_formula(f) for f in formulas]
    return cleaned

def render_formulas_html(formulas_list):
    # Display formulas in a scrollable box
    html_content = "<div style='max-height:400px; overflow-y:auto; padding:10px; background:#fff7f0; border:1px solid #ddd;'>"
    for f in formulas_list:
        html_content += f"<div style='margin:0.5em 0; font-size:1.3em; text-align:left;'>{f}</div>\n"
    html_content += "</div>"
    return html_content

# ===============================
# Launch Gradio UI
# ===============================
def launch_creative_ui():
    with gr.Blocks(title="🌟 Creative AI Mentor") as demo:
        gr.HTML("<h1>🌟 Creative AI Mentor 🌟</h1>")
        gr.HTML("<p>Upload your topics JSON, select a topic, and get <b>story-like explanations</b> with formulas rendered clearly!</p>")

        with gr.Row():
            file_input = gr.File(label="Upload Topics JSON", file_types=[".json"])
            topic_dropdown = gr.Dropdown(choices=[], label="Select Topic", interactive=True)

        explanation_html = gr.HTML("", label="AI Mentor Explanation")
        formulas_html = gr.HTML("", label="Formulas Only")

        state = gr.State({"topics": [], "labels": []})

        # --- File upload ---
        def on_upload(file):
            if not file:
                return gr.update(choices=[]), "", {"topics": [], "labels": []}
            try:
                if hasattr(file, "read"):
                    file.seek(0)
                    topics_json = json.load(file)
                else:
                    with open(file, "r", encoding="utf-8") as f:
                        topics_json = json.load(f)

                if isinstance(topics_json, dict) and "topics" in topics_json:
                    topics = topics_json["topics"]["topics"]
                elif isinstance(topics_json, list):
                    topics = topics_json
                else:
                    return gr.update(choices=[]), "Invalid JSON structure.", {"topics": [], "labels": []}

                topics = [t if isinstance(t, dict) else {} for t in topics]
                labels = [t.get("title") or t.get("content") or f"Topic {i+1}" for i, t in enumerate(topics)]

                return gr.update(choices=labels, value=labels[0] if labels else None), "", {"topics": topics, "labels": labels}
            except Exception as e:
                return gr.update(choices=[]), f"Error: {e}", {"topics": [], "labels": []}

        # --- Topic selection ---
        def on_select(label, state):
            topics = state.get("topics", [])
            labels = state.get("labels", [])
            if not topics:
                return "No topic selected.", "", state
            idx = labels.index(label)
            topic = topics[idx]

            input_json = {
                "content": topic.get("title") or topic.get("content"),
                "paragraph": topic.get("description") or topic.get("paragraph"),
                "formulas": topic.get("formulas", []),
                "figures": topic.get("resolved_figures", [])
            }

            # Call OpenAI
            explanation_md = explain_with_openai(input_json, save_to_file=f"{topic.get('title','topic')}.txt")

            # Render explanation (with original LaTeX inline)
            explanation_html_content = explanation_md.replace("\n", "<br>")

            # Extract and clean formulas
            formulas_list = extract_and_clean_formulas(explanation_md)
            formulas_rendered = render_formulas_html(formulas_list)

            return explanation_html_content, formulas_rendered, state

        file_input.change(on_upload, inputs=file_input, outputs=[topic_dropdown, explanation_html, state])
        topic_dropdown.change(on_select, inputs=[topic_dropdown, state], outputs=[explanation_html, formulas_html, state])

    demo.launch()

# ===============================
# Run
# ===============================
if __name__ == "__main__":
    launch_creative_ui()
import gradio as gr
import re

# Example function to process each formula
def process_formula(formula):
    # You can replace this with any function; here we just wrap it in a display format
    return f"Processed: $$ {formula} $$"

def extract_and_process(text_input):
    # Regex to match both inline $...$ and display $$...$$ formulas
    pattern = r"\$\$(.*?)\$\$|\$(.*?)\$"
    matches = re.findall(pattern, text_input, re.DOTALL)

    # Extract matched formulas, ignoring empty groups
    formulas = [m[0] if m[0] else m[1] for m in matches]

    # Apply the function to each formula
    processed = [process_formula(f) for f in formulas]

    # Return as a Markdown list
    if processed:
        return "\n".join([f"{i+1}. {f}" for i, f in enumerate(processed)])
    else:
        return "No formulas found in the text."

# Example placeholder text
placeholder_text = """
The Advisor processes the current training state using the input processing function 
$\phi_{\mathrm{adv}}: \left(\mathcal{M}_t, c_t, \mathcal{C}\right) \rightarrow \mathcal{S}_{\mathrm{adv}}$, 
and then the decision function $A_{\mathrm{adv}}: \mathcal{S}_{\mathrm{adv}} \rightarrow \Delta c_t$ generates configuration modifications.
"""

with gr.Blocks() as demo:
    gr.Markdown("### Extract and Process LaTeX Formulas")
    gr.Markdown("Paste your text below. All LaTeX formulas will be extracted, processed, and displayed in a list:")
    
    text_input = gr.Textbox(label="Input Text", placeholder=placeholder_text, lines=15)
    formula_list = gr.Markdown()
    
    text_input.change(extract_and_process, inputs=text_input, outputs=formula_list)

demo.launch()
