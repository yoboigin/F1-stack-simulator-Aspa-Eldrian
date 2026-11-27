import os
import secrets

from flask import Flask, flash, redirect, render_template, request, session, url_for

from queue_model import Queue

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_NAME"] = "queue_simulator"


@app.route("/")
def index():
    queue = Queue(session.get("items", []))
    return render_template(
        "index.html", items=queue.items,
        removed=session.get("removed", []), size=queue.size(),
        highlight=session.pop("highlight", False),
    )


@app.post("/queue")
@app.post("/operate")
def operate():
    queue = Queue(session.get("items", []))
    removed = list(session.get("removed", []))
    action = request.form.get("action")
    session["highlight"] = False

    if action == "enqueue":
        value = request.form.get("value", "").strip()
        if len(value) > 24:
            flash("Use at most 24 characters per value.", "warning")
        elif value and queue.size() >= 20:
            flash("Queue is full (20 items maximum).", "warning")
        elif value:
            queue.enqueue(value)
            flash(f"Enqueued {value} at the rear.", "success")
        else:
            flash("Enter a value before enqueuing.", "warning")
    elif action == "dequeue":
        value = queue.dequeue()
        if value is None:
            flash("Queue is empty. Nothing to dequeue.", "warning")
        else:
            removed.append(value)
            flash(f"Dequeued {value} from the front.", "success")
    elif action == "peek":
        value = queue.peek()
        if value is None:
            flash("Queue is empty. Nothing to peek at.", "warning")
        else:
            session["highlight"] = True
            flash(f"Front is {value}. The queue is unchanged.", "success")
    elif action == "clear":
        queue.clear()
        removed.clear()
        flash("Queue and removed items cleared.", "success")
    else:
        flash("Unknown operation.", "warning")

    session["items"] = queue.items
    session["removed"] = removed[-20:]
    return redirect(url_for("index"))


@app.get("/contact")
def contact():
    return render_template("contact.html")


if __name__ == "__main__":
    app.run(port=5001)
