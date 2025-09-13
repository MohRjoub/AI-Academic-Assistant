# navbar.py
import gradio as gr

def create_navbar(icon_b64=""):
    with gr.Row(elem_classes="navbar-container", elem_id="navbar_section"):
        with gr.Column(scale=1, min_width=300):
            if icon_b64:
                gr.HTML(f"""
                    <div class="logo-section">
                            <img class="wiggle-icon" src="data:image/png;base64,{icon_b64}" width="70" height="50" />
                        <div class="logo-text">
                            <h3>Academic Assistant</h3>                        
                        </div>
                    </div>
                """)
            else:
                gr.HTML("""
                    <div class="logo-section">
                        <div class="logo-text">
                            <h3>Academic Assistant</h3>                        
                        </div>
                    </div>
                """)

        with gr.Column(scale=1, min_width=250):
            gr.HTML("""
                <ul class="nav-links-container">
                    <li><a href="#home_section" class="nav-link"><i class="fas fa-home"></i>Home</a></li>
                    <li><a href="#upload-section" class="nav-link"><i class="fas fa-upload"></i>Upload</a></li>
                    <li><a href="#about-section" class="nav-link"><i class="fas fa-info-circle"></i>About</a></li>
                </ul>
            """)
 