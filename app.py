from datetime import datetime

from flask import Flask, flash, redirect, render_template, request, url_for
from flask_sqlalchemy import SQLAlchemy

app = Flask(__name__)
app.config["SECRET_KEY"] = "learning-project-change-me"
app.config["SQLALCHEMY_DATABASE_URI"] = "sqlite:///ai_dlc.db"
app.config["SQLALCHEMY_TRACK_MODIFICATIONS"] = False

db = SQLAlchemy(app)


class AgentLog(db.Model):
    """One submitted prompt and the mock agent's response."""

    id = db.Column(db.Integer, primary_key=True)
    user_prompt = db.Column(db.String(500), nullable=False)
    agent_steps = db.Column(db.String, nullable=False)
    # final_response = db.Column(db.Text, nullable=False)
    # created_at = db.Column(db.DateTime, nullable=False, default=datetime.utcnow)


def run_mock_agent(prompt):
    """Return example steps and an answer without calling a real AI service."""
    steps = [
        "Step 1: Read and understand the user's prompt.",
        "Step 2: Plan a response using the available information.",
        "Step 3: Prepare a concise answer.",
    ]
    response = (
        f"This is a mock response to: \"{prompt}\" "
        "A real agent could call tools and use a language model here."
    )
    return "\n".join(steps), response


@app.route("/", methods=["GET", "POST"])
def index():
    if request.method == "POST":
        # Read the named field sent by the HTML form and trim extra whitespace.
        prompt = request.form.get("user_prompt", "").strip()
        if not prompt:
            flash("Please enter a prompt before submitting.", "warning")
            return redirect(url_for("index"))

        agent_steps, final_response = run_mock_agent(prompt)
        log = AgentLog(
            user_prompt=prompt,
            agent_steps=agent_steps,
            final_response=final_response,
        )
        # Adding and committing the model instance writes it to SQLite.
        db.session.add(log)
        db.session.commit()
        return redirect(url_for("index"))

    # Query the newest saved records first, then pass them into the template.
    logs = AgentLog.query.order_by(AgentLog.created_at.desc()).all()
    return render_template("index.html", logs=logs)


# Initialize the table during import too, so both `python app.py` and
# `flask --app app run` have a ready database.
with app.app_context():
    db.create_all()


if __name__ == "__main__":
    app.run(debug=True)
