import os
import secrets

from flask import Flask, flash, redirect, render_template, request, session, url_for

from stack_model import Stack

app = Flask(__name__)
app.config["SECRET_KEY"] = os.environ.get("SECRET_KEY") or secrets.token_hex(32)
app.config["SESSION_COOKIE_NAME"] = "stack_simulator"


@app.route("/")
def index():
    stack = Stack(session.get("items", []))
    return render_template(
        "index.html", items=list(reversed(stack.items)),
        removed=session.get("removed", []), size=stack.size(),
        highlight=session.pop("highlight", False),
    )


@app.post("/stack")
@app.post("/operate")
def operate():
    stack = Stack(session.get("items", []))
    removed = list(session.get("removed", []))
    action = request.form.get("action")
    session["highlight"] = False

    if action == "push":
        value = request.form.get("value", "").strip()
        if len(value) > 24:
            flash("Use at most 24 characters per value.", "warning")
        elif value and stack.size() >= 20:
            flash("Stack is full (20 items maximum).", "warning")
        elif value:
            stack.push(value)
            flash(f"Pushed {value} onto the stack.", "success")
        else:
            flash("Enter a value before pushing.", "warning")
    elif action == "pop":
        value = stack.pop()
        if value is None:
            flash("Stack is empty. Nothing to pop.", "warning")
        else:
            removed.append(value)
            flash(f"Popped {value} from the top.", "success")
    elif action == "peek":
        value = stack.peek()
        if value is None:
            flash("Stack is empty. Nothing to peek at.", "warning")
        else:
            session["highlight"] = True
            flash(f"Top is {value}. The stack is unchanged.", "success")
    elif action == "clear":
        stack.clear()
        removed.clear()
        flash("Stack and removed items cleared.", "success")
    else:
        flash("Unknown operation.", "warning")

    session["items"] = stack.items
    session["removed"] = removed[-20:]
    return redirect(url_for("index"))


@app.get("/contact")
def contact():
    return render_template("contact.html")


if __name__ == "__main__":
    app.run(port=5000)
