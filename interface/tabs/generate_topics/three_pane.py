# interface/tabs/generate_topics/three_pane.py
import json
import re
import gradio as gr
from app.core.explainer import TopicExplainer

# Prefer your structured prompts if present; otherwise fall back safely
try:
    from app.prompts.explainer import SYSTEM_PROMPT, USER_TEMPLATE
except Exception:
    SYSTEM_PROMPT = "You are a math tutor. Explain simply but clearly. Use sections: ## Summary, ## Detailed Explanation, ## Formulas."
    USER_TEMPLATE = "Here is the topic:\n{topic}\n\nExplain it step by step with sections."


def render_three_pane_section():
    """
    Returns:
      (root, topics_radio, summary_btn, explain_btn, expl_md,
       figs_gallery, new_file_btn, formulas_btn, topics_state,
       raw_md_state, summary_state, formulas_state)
    """

    CSS = r"""
    /* Scope */
    #topics-3pane{
      --card:#fff; --border:#e5e7eb; --shadow:0 12px 24px rgba(2,6,23,.06);
      --text:#0f172a; --primary:#2563eb; --primary2:#8b5cf6; --ring:rgba(37,99,235,.20);
    }
    #topics-3pane .pane-card{
      background:var(--card); border:1px solid var(--border); border-radius:18px;
      padding:14px 16px 18px; box-shadow:var(--shadow);
    }
    /* Center container becomes bare */
    #topics-3pane .pane-center{ background:transparent; border:none; box-shadow:none; padding:0; }

    /* Vertical list + scroll */
    #topics-3pane #topics-radio{
    height: auto !important;
    margin: 0;
    padding: 0;
    }
    #topics-3pane #topics-radio .wrap{
    display: flex !important;
    flex-direction: column !important;   /* stack vertically */
    flex-wrap: nowrap !important;
    align-items: stretch;                 /* labels fill width */
    gap: 12px;
    max-height: 620px;                    /* scroll area height */
    overflow-y: auto;
    overflow-x: hidden;
    padding-right: 6px;
    }

    /* topic card style (kept) */
    #topics-3pane #topics-radio label{
    width: 100%;                          /* full width line */
    margin: 0;                            /* use gap above */
    position: relative;
    padding: 14px 16px 14px 28px;         /* room for accent */
    border-radius: 14px;
    border: 1px solid var(--border);
    background: #fff;
    line-height: 1.25;
    font-size: 1.05rem;
    font-weight: 600;
    transition: border-color .15s, box-shadow .15s, transform .08s;
    user-select: none;
    }

    /* left accent on hover/selected — unchanged */
    #topics-3pane #topics-radio label::before{
    content:"";
    position:absolute; left:10px; top:10px; bottom:10px;
    width:0; border-radius:6px;
    background:linear-gradient(180deg,#2563eb,#8b5cf6);
    opacity:0; transition: width .16s ease, opacity .16s ease;
    }
    #topics-3pane #topics-radio label:hover::before,
    #topics-3pane #topics-radio label:focus-within::before{ width:4px; opacity:1; }
    #topics-3pane #topics-radio label:has(input:checked){ border-color:#4f46e5; box-shadow:0 0 0 3px rgba(79,70,229,.15) inset, 0 14px 28px var(--ring); transform:translateY(-1px); }
    #topics-3pane #topics-radio label:has(input:checked)::before{ width:6px; opacity:1; }
    /* Full-width blue bar button */
       /* Explanation card: scrollable */
    #topics-3pane #explain-md{
      border-radius:18px; padding:16px;
      background:radial-gradient(800px 240px at 20% 0%, rgba(99,102,241,.10), transparent), #fff;
      border:1px solid var(--border);
      max-height:620px;              /* <-- scrollable area */
      overflow-y:auto; overflow-x:hidden;
    }
/* force full-width blue button */
#topics-3pane #btn-reanalyze button,
#btn-reanalyze button,
#topics-3pane #btn-reanalyze > button {
  width:100% !important;
  background:#0a7ebc !important;  /* your blue */
  color:#fff !important;
  border:0 !important;
  border-radius:12px !important;
  padding:14px 18px !important;
  font-weight:800 !important;
  letter-spacing:.2px !important;
}
#btn-reanalyze button:hover{ filter:brightness(.96); transform:translateY(-1px); }

    """

    # ----------------------------
    # Helpers (logic from the 2nd version, adapted)
    # ----------------------------
    def parse_explanation_sections(full_md: str):
        """Extract Summary, Detailed Explanation, and clean Formulas from the LLM Markdown."""
        summary_match = re.search(r"##\s*Summary([\s\S]*?)(##|$)", full_md)
        detail_match = re.search(
            r"##\s*Detailed\s*Explanation([\s\S]*?)(##|$)", full_md)
        formulas_match = re.search(r"##\s*Formulas([\s\S]*?)(##|$)", full_md)

        summary_md = summary_match.group(1).strip(
        ) if summary_match else "_No summary found._"
        explanation_md = detail_match.group(1).strip(
        ) if detail_match else "_No detailed explanation found._"
        formulas_md = formulas_match.group(1).strip(
        ) if formulas_match else "_No formulas found._"

        # Extract LaTeX fragments and present each as display math
        formulas_raw = re.findall(
            r"(\${1,2}[\s\S]*?\${1,2})", formulas_md, flags=re.DOTALL)
        meaningful = []
        for f in formulas_raw:
            clean = f.strip("$").strip()
            if len(clean) > 1 and clean.lower() not in {"llm", "prompt", "adv", "eval", "opt"}:
                meaningful.append(f"$$\n{clean}\n$$")
        formulas_text = "\n".join(
            meaningful) if meaningful else "_No meaningful formulas detected._"
        return summary_md, explanation_md, formulas_text

    def _normalize_payload(topic_json):
        """Wrap single topic or list into {'topics':[...]} for the explainer."""
        if isinstance(topic_json, dict):
            return {"topics": [topic_json]}
        try:
            parsed = json.loads(topic_json)
            if isinstance(parsed, dict) and "topics" in parsed:
                return parsed
            return {"topics": parsed if isinstance(parsed, list) else [parsed]}
        except Exception:
            return {"topics": [topic_json]}

    def generate_full_explanation(topic_json):
        """Call TopicExplainer → split into (summary, explanation, formulas)."""
        if not topic_json:
            return "_No topic selected._", "_No topic selected._", "_No topic selected._"

        explainer = TopicExplainer()
        payload = _normalize_payload(topic_json)
        result = explainer.explain_topics_with_ai(
            payload, SYSTEM_PROMPT, USER_TEMPLATE)

        # Prefer key by 'content' or 'title'
        key = None
        if isinstance(topic_json, dict):
            key = topic_json.get("content") or topic_json.get("title")
        explanation_full = (
            result.get(key, next(iter(result.values()),
                       "_No explanation available._"))
            if isinstance(result, dict) else
            (result if isinstance(result, str)
             else json.dumps(result, ensure_ascii=False))
        )

        # Parse into sections
        summary_md, explanation_md, formulas_md = parse_explanation_sections(
            explanation_full)

        # Add a nice title + optional intro
        title = "Untitled"
        intro = ""
        if isinstance(topic_json, dict):
            title = topic_json.get("content") or topic_json.get(
                "title") or "Untitled"
            intro = topic_json.get("paragraph") or topic_json.get(
                "description") or ""
        explanation_md = f"## {title}\n\n{intro}\n\n### Detailed Explanation\n\n{explanation_md}"
        summary_md = f"### Summary\n\n{summary_md}"
        formulas_md = f"### Formulas\n\n{formulas_md}"
        return summary_md, explanation_md, formulas_md

    def get_selected_topic(topics, selected_index):
        """Support index or title; topics can be list or JSON string."""
        if not topics or selected_index is None:
            return {}
        try:
            if isinstance(topics, str):
                topics = json.loads(topics)
        except Exception:
            pass

        if isinstance(selected_index, int):
            return topics[selected_index] if 0 <= selected_index < len(topics) else {}

        if isinstance(selected_index, str) and selected_index.isdigit():
            i = int(selected_index)
            return topics[i] if 0 <= i < len(topics) else {}

        if isinstance(selected_index, str):
            for t in topics:
                if isinstance(t, dict) and (t.get("content") or t.get("title")) == selected_index:
                    return t
        return {}

    def figures_for_topic(topic):
        """
        Build (path, caption) list for gr.Gallery.
        Expect topic["resolved_figures"] = [{stored_path, caption, ...}, ...]
        Fallback to topic["figures"] if needed (but that usually has DI coords only).
        """
        items = []
        if not isinstance(topic, dict):
            return items

        # Preferred: resolved_figures (already mapped to stored paths)
        for f in topic.get("resolved_figures", []):
            path = f.get("stored_path")
            cap = f.get("caption") or f"Figure (p{f.get('page')})"
            if path:
                items.append((path, cap))

        # Optional fallback: raw 'figures' if they already contain file paths (rare)
        if not items:
            for f in topic.get("figures", []):
                path = f.get("stored_path") or f.get("path")
                cap = f.get("caption") or "Figure"
                if path:
                    items.append((path, cap))
        return items
    LOADING_HTML = """
<div class="explain-loading">
  <div class="spinner"></div>
  <div>Generating explanation…</div>
  <div class="skeleton s1"></div>
  <div class="skeleton s2"></div>
  <div class="skeleton s3"></div>
  <div class="skeleton s4"></div>
</div>
"""
    # ----------------------------
    # UI
    # ----------------------------
    with gr.Column(visible=False, elem_id="topics-3pane") as root:
        gr.HTML(f"<style>{CSS}</style>")

        with gr.Row(equal_height=False):
            # LEFT
            with gr.Column(scale=3, min_width=500, elem_classes=["pane-card", "topics-card"]):
                gr.HTML("<h1 style='text-align:center; margin:0'>Topics</h1>")
                topics_radio = gr.Radio(
                    choices=[],
                    label=None,
                    show_label=False,
                    interactive=True,
                    elem_id="topics-radio"
                )

                explain_btn = gr.Button(
                    "Explain", variant="primary", elem_id="btn-explain")
                with gr.Row():
                    summary_btn = gr.Button(
                        "Summary",       variant="secondary", interactive=False, elem_id="btn-summary")
                    formulas_btn = gr.Button(
                        "View formulas", variant="secondary", interactive=False, elem_id="btn-formulas")

            # CENTER (no heading; clean card feel)
            with gr.Column(scale=6, elem_classes=["pane-center"]):
                # Use Markdown so LaTeX is rendered (MathJax)
                expl_md = gr.Markdown("", elem_id="explain-md", visible=False)

            # RIGHT
            with gr.Column(scale=3, elem_classes=["pane-card"], visible=False) as figs_section:
                gr.Markdown("### Figures")
                figs_gallery = gr.Gallery(
                    show_label=False, columns=1, height=620, elem_id="figs-gallery"
                )

        with gr.Row():
            new_file_btn = gr.Button(
                "Try another file", variant="primary", elem_id="btn-reanalyze")

    # ----------------------------
    # States
    # ----------------------------
    # list of topic dicts (ideally with resolved_figures)
    topics_state = gr.State([])
    # full explanation (we store the formatted "Explanation" section here)
    raw_md_state = gr.State("")
    summary_state = gr.State("")  # summary markdown
    formulas_state = gr.State("")  # formulas markdown

    # ----------------------------
    # Wiring
    # ----------------------------

    # Change of selected topic → update right "Figures" live
    def _on_topic_change(topics, idx):
        topic = get_selected_topic(topics, idx)
        items = figures_for_topic(topic)
        # hide explanation until user clicks Explain again
        return (
            items,                              # figs_gallery
            # figs_section (show/hide whole card)
            gr.update(visible=bool(items)),
            gr.update(visible=False),           # expl_md
        )

    topics_radio.change(
        fn=_on_topic_change,
        inputs=[topics_state, topics_radio],
        outputs=[figs_gallery, figs_section, expl_md]   
    )

    # Explain → compute all sections & enable buttons; show the full explanation by default
    def _explain_and_show(topics, idx):
        topic = get_selected_topic(topics, idx)
        s, full, f = generate_full_explanation(topic)
        return (
            s,                 # summary_state
            # raw_md_state (we store "Explanation" section here)
            full,
            f,                 # formulas_state
            full,              # expl_md → show Explanation by default
            gr.update(visible=True),      # reveal explanation card
            gr.update(interactive=True),  # enable Summary
            gr.update(interactive=True),  # enable Formulas
        )

    explain_btn.click(
        fn=lambda: (LOADING_HTML, gr.update(visible=True), gr.update(
            interactive=False), gr.update(interactive=False)),
        inputs=None,
        outputs=[expl_md, expl_md, summary_btn, formulas_btn],
    ).then(
        # Step 2: Actually compute; populate states; show detailed explanation; enable buttons
        fn=lambda topics, idx: (
            lambda sdf: (sdf[0], sdf[1], sdf[2], sdf[1], gr.update(
                visible=True), gr.update(interactive=True), gr.update(interactive=True))
        )(generate_full_explanation(get_selected_topic(topics, idx))),
        inputs=[topics_state, topics_radio],
        outputs=[summary_state, raw_md_state, formulas_state,
                 expl_md, expl_md, summary_btn, formulas_btn],
    )

    # Show only Summary in the center card
    summary_btn.click(
        fn=lambda s: s if s else "_No summary available._",
        inputs=[summary_state],
        outputs=[expl_md]
    )

    # Show only Formulas (clean $$ display) in the center card
    formulas_btn.click(
        fn=lambda f: f if f else "_No meaningful formulas detected._",
        inputs=[formulas_state],
        outputs=[expl_md]
    )

    return (
        root,
        topics_radio,
        summary_btn,
        explain_btn,
        expl_md,
        figs_gallery,
        new_file_btn,
        formulas_btn,
        topics_state,
        raw_md_state,
        summary_state,
        formulas_state,
    )
