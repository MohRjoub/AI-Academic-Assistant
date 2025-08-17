# loginUi/login_page.py

import gradio as gr
from .login_constants import GOOGLE_ICON, MICROSOFT_ICON
from .login_utils import simulate_login, form_login


def get_login_ui():
    login_status = gr.Textbox(
        visible=False, interactive=False, label="Login Status")
    login_state = gr.State(False)

    with gr.Column(elem_id="login-section", visible=True, elem_classes=["login-container"]) as login_view:

        gr.HTML("""
        <div style="text-align: center; margin-bottom: 30px;">
            <h2 class="title">Welcome Back 👋</h2>
            <p class="subtitle">Login to start building your personalized study plan</p>
        </div>
        """)

        email_input = gr.Textbox(
            label="Email", placeholder="you@example.com", interactive=True)
        password_input = gr.Textbox(
            label="Password",
            type="password",
            placeholder="Enter your password",
            interactive=True)
        login_btn = gr.Button("Login", variant="primary",
                              elem_id="custom-login-btn")

        login_message = gr.Textbox(
            visible=False,
            interactive=False,
            label="Message",
            lines=2,
            elem_id="login-message")

        login_btn.click(
            fn=form_login, inputs=[
                email_input, password_input], outputs=[
                login_message, login_state, login_view, login_view])

        gr.HTML("<hr style='margin: 30px 0;'>")

        with gr.Row(equal_height=True, elem_id="social-login-row", elem_classes=["social-login"]):
            google_btn = gr.Button(
                value="Continue with Google",
                elem_id="google-login",
                icon=GOOGLE_ICON,
                scale=1,
                variant="secondary",
                elem_classes=["social-btn"],
            )
            microsoft_btn = gr.Button(
                value="Continue with Microsoft",
                elem_id="microsoft-login",
                icon=MICROSOFT_ICON,
                scale=1,
                variant="secondary",
                elem_classes=["social-btn"],
            )

    return login_view, login_status, login_state, google_btn, microsoft_btn
