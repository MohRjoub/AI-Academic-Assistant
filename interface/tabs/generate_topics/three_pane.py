# interface/tabs/generate_topics/three_pane.py
import json
import gradio as gr
from app.core.explainer import TopicExplainer


def render_three_pane_section():
    """
    Returns: (root, topics_radio, summary_btn, explain_btn, expl_md,
              figs_gallery, new_file_btn, formulas_btn, topics_state)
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

    /* Radio list container */
    #topics-3pane #topics-radio .wrap{
    max-height:560px;               /* taller to show more items */
    overflow-y:auto; padding-right:6px;
    }

    /* Topic pill */
    #topics-3pane #topics-radio label{
    position:relative;
    cursor:pointer;
    padding:14px 16px;
    margin:8px 2px;
    border-radius:14px;
    border:1px solid var(--border);
    background:#ffffff;
    white-space:normal;             /* allow multi-line */
    line-height:1.25;
    font-size:1.05rem;              /* bigger! */
    font-weight:600;                /* bolder! */
    letter-spacing:.1px;
    transition:background .15s, border-color .15s, box-shadow .15s, transform .08s;
    }

    #topics-3pane #topics-radio label:hover{
    background:#f1f5f9;
    transform:translateY(-1px);
    }

    #topics-3pane #topics-radio label:has(input:checked){
    background:linear-gradient(90deg, rgba(37,99,235,.10), rgba(139,92,246,.10));
    border-color:rgba(37,99,235,.55);
    box-shadow:0 10px 28px var(--ring);
    }

    /* Explanation block */
    #topics-3pane #explain-md{
    border-radius:18px; padding:14px;
    background:radial-gradient(800px 240px at 20% 0%, rgba(99,102,241,.10), transparent), #fff;
    border:1px solid var(--border);
    }

    /* Figures */
    #topics-3pane #figs-gallery{ height:620px; overflow-y:auto; }
    #topics-3pane #figs-gallery .grid{ grid-template-columns:1fr !important; gap:12px !important; }
    #topics-3pane #figs-gallery img{ border-radius:14px; border:1px solid var(--border); box-shadow:var(--shadow); }

    /* Buttons */
    #topics-3pane #btn-explain>button{
    width:100%; background:linear-gradient(90deg, var(--primary), var(--primary2));
    color:#fff; border:0; font-weight:700; box-shadow:0 10px 22px rgba(37,99,235,.22);
    }
    #topics-3pane #btn-explain>button:hover{ transform:translateY(-1px); }
    #topics-3pane #btn-summary>button, #topics-3pane #btn-formulas>button{
    width:100%; background:#f8fafc; border:1px solid var(--border); color:var(--text);
    }
    #topics-3pane #btn-summary>button:disabled, #topics-3pane #btn-formulas>button:disabled{
    background:#eef2f7; border-color:#e2e8f0; color:#94a3b8;
    }
    /* --- Topic card: left accent line on hover/selected --- */
    #topics-3pane #topics-radio label{
    position: relative;
    padding-left: 26px;              /* reserve space so nothing shifts */
    user-select: none;               /* avoid blue text selection flash */
    }

    /* base (hidden) accent */
    #topics-3pane #topics-radio label::before{
    content:"";
    position:absolute; left:10px; top:10px; bottom:10px;
    width:0; border-radius:6px;
    background:linear-gradient(180deg,#6366f1,#a855f7);
    opacity:0; transition: width .15s ease, opacity .15s ease;
    }

    /* hover: show a thin line only (no background tint) */
    #topics-3pane #topics-radio label:hover::before,
    #topics-3pane #topics-radio label:focus-within::before{
    width:4px; opacity:1;
    }

    /* selected: keep the line, a bit stronger color */
    #topics-3pane #topics-radio label:has(input:checked)::before{
    width:6px; opacity:1;
    background:linear-gradient(180deg,#2563eb,#8b5cf6);
    }
    /* Make the Topics card a fixed-height flex column */
    #topics-3pane .topics-card{
    display:flex;
    flex-direction:column;
    height:70vh;            /* adjust: 60–80vh works nicely */
    min-height:420px;
    max-height:82vh;
    }

    /* Let the Radio take the available space and scroll */
    #topics-3pane .topics-card #topics-radio{
    flex:1 1 0;
    min-height:0;           /* critical so overflow works inside flex items */
    }
    #topics-3pane .topics-card #topics-radio .wrap{
    height:100%;
    max-height:none;        /* override earlier cap */
    overflow-y:auto;
    overflow-x:hidden;
    padding-right:8px;      /* keep scrollbar off the text */
    }

    /* Keep buttons pinned at the bottom (no scrolling) */
    #topics-3pane .topics-card #btn-explain,
    #topics-3pane .topics-card #btn-summary,
    #topics-3pane .topics-card #btn-formulas{
    margin-top:10px;
    flex:0 0 auto;
    }

    """

    # ---------- OpenAI explainer ----------

    def generate_full_explanation(topic_json):
        if not topic_json:
            return "No topic selected."
        ex = TopicExplainer()
        system = "You are a math tutor. Explain simply but clearly."
        user = "Here is the topic:\n{topic}\n\nExplain it step by step."

        # normalize to {"topics":[...]}
        if isinstance(topic_json, dict):
            payload = topic_json if ("topics" in topic_json and isinstance(
                topic_json["topics"], list)) else {"topics": [topic_json]}
        else:
            try:
                parsed = json.loads(topic_json)
                payload = parsed if (isinstance(parsed, dict) and "topics" in parsed) else {
                    "topics": parsed if isinstance(parsed, list) else [parsed]}
            except Exception:
                payload = {"topics": [topic_json]}
        result = ex.explain_topics_with_ai(payload, system, user)

        if isinstance(result, dict):
            key = topic_json.get("content") or topic_json.get(
                "title") if isinstance(topic_json, dict) else None
            if key and key in result:
                return result[key]
            return next(iter(result.values()), "_No explanation available._")
        if isinstance(result, str):
            return result
        try:
            return json.dumps(result, ensure_ascii=False)
        except Exception:
            return str(result)

    # ---------- UI ----------
    with gr.Column(visible=False, elem_id="topics-3pane") as root:
        gr.HTML(f"<style>{CSS}</style>")

        with gr.Row(equal_height=True):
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

            # CENTER (no heading; collapses when explanation hidden)
            with gr.Column(scale=6, elem_classes=["pane-center"]):
                expl_md = gr.HTML("", elem_id="explain-md", visible=False)

            # RIGHT
            with gr.Column(scale=3, elem_classes=["pane-card"]):
                gr.Markdown("### Figures")
                figs_gallery = gr.Gallery(
                    show_label=False, columns=1, height=620, elem_id="figs-gallery")

        with gr.Row():
            new_file_btn = gr.Button(
                "Upload another file", variant="secondary")

    topics_state = gr.State([])

    # helper to fetch selected topic (index or title-safe)
    def get_selected_topic(topics, selected_index):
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

    # Explain → write HTML, then show explanation & enable the two buttons
    explain_btn.click(
        fn=lambda topics, idx: generate_full_explanation(
            get_selected_topic(topics, idx)),
        inputs=[topics_state, topics_radio],
        outputs=[expl_md]
    ).then(
        fn=lambda: (gr.update(visible=True), gr.update(
            interactive=True), gr.update(interactive=True)),
        inputs=None,
        outputs=[expl_md, summary_btn, formulas_btn]
    )

    return (
        root,           # topics_root
        topics_radio,
        summary_btn,
        explain_btn,
        expl_md,
        figs_gallery,
        new_file_btn,
        formulas_btn,
        topics_state
    )
