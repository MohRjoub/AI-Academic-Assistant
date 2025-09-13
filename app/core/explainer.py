import json
import re
import uuid
import markdown
from app.services.open_ai.openai import OpenAIClient


class TopicExplainer:
    """
    Handles topic explanation with formulas, AI, and Markdown → HTML rendering.
    Supports multiple topics at once.
    """
    MAX_FORMULAS = 10
    MAX_PARAGRAPH_LENGTH = 2000

    def __init__(self) -> None:
        self.client = OpenAIClient()

    def clean_formula(self, latex_str: str) -> str:
        """Remove extra spaces and clean OCR LaTeX formulas."""
        latex_str = re.sub(
            r'\\([a-zA-Z]+)\s*\{\s*([^\{\}]+?)\s*\}',
            lambda m: f"\\{m.group(1)}{{{m.group(2).replace(' ', '')}}}",
            latex_str,
        )
        latex_str = re.sub(r'([a-zA-Z])\s+', r'\1', latex_str)
        latex_str = re.sub(r'\s+', ' ', latex_str)
        return latex_str.strip()

    def trim_topic_for_ai(self, topic_json: dict) -> dict:
        """Limit paragraph and formulas before sending to AI."""
        formulas = topic_json.get("formulas", [])[: self.MAX_FORMULAS]
        paragraph = topic_json.get("paragraph", "")
        if len(paragraph) > self.MAX_PARAGRAPH_LENGTH:
            paragraph = paragraph[: self.MAX_PARAGRAPH_LENGTH] + " ..."
        return {
            "content": topic_json.get("content", ""),
            "paragraph": paragraph,
            "formulas": formulas,
            "figures": topic_json.get("figures", []),
        }

    def fix_latex_rendering(self, text: str) -> str:
        """Ensure inline and block LaTeX renders correctly."""
        text = re.sub(r"\(\s*\$(.+?)\$\s*\)", r"$\1$", text)
        text = re.sub(r"\\\(\s*(.+?)\s*\\\)", r"$\1$", text)
        return text

    def markdown_to_html(self, md_text: str) -> str:
        """Convert Markdown to HTML and attach MathJax rendering."""
        container_id = f"mathjax-{uuid.uuid4().hex}"
        html_content = markdown.markdown(
            md_text, extensions=["fenced_code", "tables"]
        )
        mathjax_html = f"""
        <div id="{container_id}">
            {html_content}
        </div>
        <script type="text/javascript" async
            src="https://cdn.jsdelivr.net/npm/mathjax@3/es5/tex-mml-chtml.js"></script>
        <script type="text/javascript">
            MathJax.typesetPromise([document.getElementById('{container_id}')])
                .catch(console.error);
        </script>
        <style>
            body {{font-family: Arial, sans-serif; line-height: 1.6; font-size: 16px;}}
            p {{margin-bottom: 1em;}}
            h1, h2, h3, h4 {{margin-top: 1em; margin-bottom: 0.5em;}}
            ul, ol {{margin-left: 1.5em; margin-bottom: 1em;}}
            .mjx-chtml {{font-size: 1.5em !important; line-height: 1.5 !important;}}
            .MathJax_Display {{margin: 1em 0; font-size: 1.6em !important;}}
        </style>
        """
        return mathjax_html

    def explain_topics_with_ai(
        self,
        json_data: dict,
        system_prompt: str,
        user_template: str,
        temperature: float = 0.85,
        save_to_file: str | None = None,
    ) -> dict:
        """
        Accepts JSON with multiple topics and returns a dict with HTML explanations.
        Output format: {topic_content: html_string, ...}
        """
        results = {}
        for topic in json_data.get("topics", []):
            topic_trimmed = self.trim_topic_for_ai(topic)

            cleaned_formulas = []
            for formula in topic_trimmed.get("formulas", []):
                if "value" in formula:
                    val = self.clean_formula(formula["value"])
                    kind = formula.get("kind", "inline")
                    cleaned_formulas.append(
                        f"${val}$" if kind == "inline" else f"$$ {val} $$"
                    )
            topic_trimmed["formulas"] = cleaned_formulas

            user_prompt = user_template.format(
                topic=json.dumps(topic_trimmed, ensure_ascii=False, indent=2)
            )

            messages = [
                {"role": "system", "content": system_prompt},
                {"role": "user", "content": user_prompt},
            ]

            explanation_md = self.client.chat(
                messages, temperature=temperature)
            explanation_md = self.fix_latex_rendering(explanation_md)
            html_output = self.markdown_to_html(explanation_md)

            # Save individual topic if needed
            if save_to_file:
                safe_filename = re.sub(
                    r"[^\w\-_\. ]", "_", topic_trimmed.get("content", "topic")
                )
                with open(f"{safe_filename}.md", "w", encoding="utf-8") as file:
                    file.write(explanation_md)

            results[topic_trimmed.get("content", "topic")] = html_output

        return results
