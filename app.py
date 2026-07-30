from flask import Flask, render_template, request, jsonify, redirect, session
from ai_engine import analyze_student, analyze_curriculum, extract_text

app = Flask(__name__)
app.secret_key = "secret"

USERNAME = "admin"
PASSWORD = "1234"


@app.route("/login", methods=["GET","POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == USERNAME and request.form["password"] == PASSWORD:
            session["user"] = USERNAME
            return redirect("/")
    return render_template("login.html")


@app.route("/logout")
def logout():
    session.pop("user", None)
    return redirect("/login")


@app.route("/")
def index():
    if "user" not in session:
        return redirect("/login")
    return render_template("index.html")


@app.route("/analyze", methods=["POST"])
def analyze():

    mode = request.form.get("mode", "student")
    text = request.form.get("skills","").lower()

    if "resume" in request.files and request.files["resume"].filename:
        file = request.files["resume"]
        text += " " + extract_text(file)

    if mode == "institution":
        result = analyze_curriculum(text)
    else:
        result = analyze_student(text)

    return jsonify(result)


if __name__ == "__main__":
    app.run(debug=True)