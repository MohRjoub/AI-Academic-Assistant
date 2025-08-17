"""Study Plan tab: UI + simple mock plan generator."""
import random
from datetime import datetime, timedelta
import gradio as gr


CSS_PATH = "interface/tabs/plan/style.css"

with open(CSS_PATH, "r", encoding="utf-8") as f:
    css = f.read()


def generate_study_plan(
        subject: str,
        duration_days: int,
        hours_per_day: float,
        goals: str) -> dict:
    """Create a simple mock study plan dictionary."""
    topics_db = {
        "Mathematics": [
            "Algebra",
            "Calculus",
            "Statistics",
            "Geometry",
            "Trigonometry",
            "Linear Algebra"],
        "Computer Science": [
            "Data Structures",
            "Algorithms",
            "Database Systems",
            "Web Development",
            "Machine Learning",
            "Software Engineering"],
        "Physics": [
            "Classical Mechanics",
            "Thermodynamics",
            "Electromagnetism",
            "Quantum Physics",
            "Optics",
            "Nuclear Physics"],
        "Chemistry": [
            "Organic Chemistry",
            "Inorganic Chemistry",
            "Physical Chemistry",
            "Biochemistry",
            "Analytical Chemistry"],
        "Biology": [
            "Cell Biology",
            "Genetics",
            "Ecology",
            "Human Anatomy",
            "Molecular Biology",
            "Evolution"],
        "History": [
            "Ancient History",
            "Medieval History",
            "Modern History",
            "World Wars",
            "Cultural History",
            "Political History"],
        "Literature": [
            "Poetry Analysis",
            "Novel Studies",
            "Drama",
            "Literary Theory",
            "Creative Writing",
            "Comparative Literature"]}

    topics = topics_db.get(
        subject, ["Topic 1", "Topic 2", "Topic 3", "Topic 4", "Topic 5"])

    study_plan = {
        "subject": subject,
        "duration": f"{duration_days} days",
        "daily_hours": hours_per_day,
        "goals": goals,
        "generated_date": datetime.now().strftime("%Y-%m-%d"),
        "days": []
    }

    for day in range(1, int(duration_days) + 1):
        day_topics = random.sample(topics, min(2, len(topics)))

        day_plan = {
            "day": day,
            "date": (
                datetime.now() +
                timedelta(
                    days=day -
                    1)).strftime("%Y-%m-%d"),
            "title": f"Day {day}: {', '.join(day_topics)}",
            "topics": day_topics,
            "activities": []}

        if hours_per_day >= 2:
            day_plan["activities"] = [
                f"Study {day_topics[0]} (60 min)",
                f"Practice {day_topics[1] if len(day_topics) > 1 else day_topics[0]} (30 min)",
                "Review & Notes (30 min)" if hours_per_day >= 3 else "Quick Review (15 min)"]
        else:
            day_plan["activities"] = [
                f"Focus on {day_topics[0]} ({int(hours_per_day * 60)} min)"]

        day_plan["estimated_hours"] = hours_per_day
        study_plan["days"].append(day_plan)

    return study_plan


def format_study_plan_html(study_plan: dict) -> str:
    """Convert a study plan dict into styled HTML."""
    if not study_plan:
        return (
            "<div class='no-plan'>No study plan generated yet. "
            "Please fill in the form and click 'Generate Study Plan'.</div>"
        )

    html = f"""
    <div class='study-plan-container'>
    <div class='plan-header'>
        <h1>{study_plan['subject']} <span class='gradient-text'>Study Plan</span></h1>
        <div class='plan-meta'>
        <span class='meta-item'>📅 Duration: {study_plan['duration']} days</span>
        <span class='meta-item'>⏰ Daily: {study_plan['daily_hours']} hours</span>
        </div>
        <div class='goals-section'>
        <h3>🎯 Learning Goals:</h3>
        <p>{study_plan['goals']}</p>
        </div>
    </div>
    <div class='days-container'>
    """

    days_per_week = 7
    total_days = len(study_plan['days'])

    for week_start in range(0, total_days, days_per_week):
        week_end = min(week_start + days_per_week, total_days)
        week_number = (week_start // days_per_week) + 1
        week_days = study_plan['days'][week_start:week_end]

        html += f"""
        <div class="week-section">
            <h2 class="week-title">Week {week_number} (Days {week_start + 1}-{week_end})</h2>
            <div class="daily-grid">
        """

        for day_plan in week_days:
            activities_html = ''.join(
                [f"<li>{activity}</li>" for activity in day_plan['activities']])
            html += f"""
            <div class="day-card">
                <div class="day-header">
                    <h4>Day {day_plan['day']}</h4>
                    <div class="day-date">{day_plan['date']}</div>
                </div>
                <div class="day-topics">
                    <strong>Topics:</strong> {', '.join(day_plan['topics'])}
                </div>
                <ul class="activities-list">
                    {activities_html}
                </ul>
                <div class="time-estimate">Est. {day_plan['estimated_hours']} hours</div>
            </div>
            """

        html += """
            </div>
        </div>
        """

    html += f"""
        </div>
        <div class="plan-footer">
            <p>💡 <strong>Tip:</strong> Adjust your schedule as needed and track your progress daily!</p>
            <p>Generated on: {study_plan['generated_date']}</p>
        </div>
    </div>
    """

    return html


def create_study_plan_interface(
    subject: str, duration_days: int, hours: float, goals: str
) -> tuple[str, str]:
    """Generate and format a study plan for the given subject.

    Args:
        subject (str): The name of the subject to create a plan for.
        duration_days (int): Total number of days for the plan.
        hours (float): Study hours per day.
        goals (str): Specific learning goals for the subject.

    Returns:
        tuple[str, str]:
            - HTML string of the formatted study plan or an error message.
            - Status message indicating success or failure.
    """
    try:
        study_plan = generate_study_plan(subject, duration_days, hours, goals)
        html_output = format_study_plan_html(study_plan)
        return html_output, f"✅ Study plan generated successfully for {subject}!"
    except (ValueError, RuntimeError) as exc:
        error_html = "<div class='error'>Failed to generate study plan. Please try again.</div>"
        return error_html, f"❌ Error: {exc}"


def get_study_plan_tab():
    """Render the 'Study Plan' tab in the UI.

    Creates a layout containing the plan generator form and displays
    the generated plan in a styled HTML section.
    """
    with gr.TabItem("Study Plan"):
        with gr.Column():
            gr.HTML("""
            <section style="padding: 40px 0; text-align: center;
            background: linear-gradient(135deg, #e0f2fe 0%, #ede9fe 100%);
            color: white; border-radius: 15px; margin-bottom: 30px;">
                <h2 class="gradient-text">Study Plan Generator</h2>
            </section>
            """)

            with gr.Row():
                with gr.Column(scale=1):
                    duration_days = gr.Slider(
                        1,
                        365,
                        step=1,
                        value=7,
                        label="📅 Duration (days)",
                        elem_classes="custom-slider")
                    hours = gr.Slider(
                        0.5,
                        8,
                        step=0.5,
                        value=2,
                        label="⏰ Daily Study Hours",
                        elem_classes="custom-slider")
                    goals = gr.Textbox(
                        label="🎯 Learning Goals",
                        lines=3,
                        value="Master the fundamentals and build practical skills")
                    generate_btn = gr.Button(
                        "Generate Study Plan",
                        variant="primary",
                        elem_id="generate-btn")
                    status = gr.Textbox(label="Status", interactive=False)

                with gr.Column(scale=2):
                    study_plan_display = gr.HTML(
                        "<div class='no-plan'>No study plan generated yet.</div>")

            def handle_generation(duration_days, hours, goals):
                return create_study_plan_interface(
                    "Mathematics", duration_days, hours, goals)

            generate_btn.click(  # pylint: disable=no-member
                fn=handle_generation,
                inputs=[duration_days, hours, goals],
                outputs=[study_plan_display, status]
            )

        gr.HTML(f"<style>{css}</style>")
