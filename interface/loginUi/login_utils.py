import gradio as gr


def simulate_login(provider):
    return f"Logged in with {provider}", True, gr.update(
        visible=False), gr.update(visible=True)


def form_login(email, password):
    if not email or not password:
        return "Please enter email and password.", False, gr.update(
            visible=True), gr.update(visible=False)
    # Replace with actual auth logic
    return f"Logged in as {email}", True, gr.update(
        visible=False), gr.update(visible=True)
