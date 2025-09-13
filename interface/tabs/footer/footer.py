import gradio as gr


def create_footer(icon_b64=""):
    with gr.Column(elem_classes="footer-container", elem_id="footer_section"):
        with gr.Row(elem_classes="footer-content"):
            with gr.Column(scale=1, min_width=250):
                if icon_b64:
                    gr.HTML(f"""
                    <div class="footer-brand">
                        <div class="footer-logo">
                            <img class="footer-icon" src="data:image/png;base64,{icon_b64}" width="50" height="50" />
                            <div class="footer-logo-text">
                                <h3>Academic Assistant</h3>
                            </div>
                        </div>
                    </div>
                    """)
                else:
                    gr.HTML("""
                    <div class="footer-brand">
                        <div class="footer-logo">
                            <div class="footer-logo-text">
                                <h3>Academic Assistant</h3>
                            </div>
                        </div>
                    </div>
                    """)

            with gr.Column(scale=1, min_width=200):
                gr.HTML("""
                <div class="footer-actions">
                    <a href="#navbar_section" class="back-to-top-btn"> Back to Top </a>
                </div>
                """)

        gr.HTML("""
        <div class="footer-bottom">
            <div class="footer-divider"></div>
            <div class="copyright">
                <p>© 2025 AI Academic Assistant | Developed by Team F</p>
            </div>
        </div>
        """)
