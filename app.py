from flask import Flask, render_template, request, redirect, session, flash
from db import Base, engine, SessionLocal
from ai import analyze_resume
import models
import PyPDF2
import docx
import json
from dotenv import load_dotenv
import os

load_dotenv()

app = Flask(__name__)
app.secret_key = os.getenv("SECRET_KEY")

# Create tables
Base.metadata.create_all(bind=engine)


@app.route("/")
def home():

    if "user" in session:
        return redirect("/dashboard")

    return redirect("/login")


# =========================
# SIGNUP
# =========================
@app.route("/signup", methods=["GET", "POST"])
def signup():

    db = SessionLocal()

    try:

        if request.method == "POST":

            email = request.form.get("email")
            password = request.form.get("password")

            # Check existing user
            existing_user = db.query(models.User).filter_by(
                email=email
            ).first()

            if existing_user:
                flash("Email already exists")
                return redirect("/signup")

            # Create new user
            user = models.User(
                email=email,
                password=password
            )

            db.add(user)
            db.commit()

            flash("Account created successfully")
            return redirect("/login")

        return render_template("signup.html")

    finally:
        db.close()


# =========================
# LOGIN
# =========================
@app.route("/login", methods=["GET", "POST"])
def login():

    db = SessionLocal()

    try:

        if request.method == "POST":

            email = request.form.get("email")
            password = request.form.get("password")

            user = db.query(models.User).filter_by(
                email=email,
                password=password
            ).first()

            if user:

                session["user"] = user.email

                return redirect("/dashboard")

            else:
                flash("Invalid Credential")
                return redirect("/login")

        return render_template("login.html")

    finally:
        db.close()


# =========================
# DASHBOARD
# =========================
@app.route("/dashboard", methods=["GET", "POST"])
def dashboard():

    if "user" not in session:
        return redirect("/login")

    result = None

    if request.method == "POST":

        user_goal = request.form.get("role")
        resume_text = request.form.get("resume")

        # File handling
        file = request.files.get("file")

        if file and file.filename != "":

            # PDF file
            if file.filename.endswith(".pdf"):

                try:

                    pdf_reader = PyPDF2.PdfReader(file)

                    text = ""

                    for page in pdf_reader.pages:
                        text += page.extract_text() or ""

                    resume_text = text

                except Exception as e:

                    result = {
                        "error": f"PDF error: {str(e)}"
                    }

            # DOCX file
            elif file.filename.endswith(".docx"):

                try:

                    doc = docx.Document(file)

                    text = ""

                    for para in doc.paragraphs:
                        text += para.text + "\n"

                    resume_text = text

                except Exception as e:

                    result = {
                        "error": f"DOCX error: {str(e)}"
                    }

        # AI analysis
        if user_goal and resume_text:

            try:

                result = analyze_resume(
                    resume_text,
                    user_goal
                )

                db = SessionLocal()

                user = db.query(models.User).filter_by(
                    email=session["user"]
                ).first()

                report = models.Report(
                    user_id=user.id,
                    resume_text=resume_text,
                    result=json.dumps(result)
                )

                db.add(report)
                db.commit()

                db.close()

            except Exception as e:

                result = {
                    "error": f"AI error: {str(e)}"
                }

    return render_template(
        "dashboard.html",
        user=session["user"],
        result=result
    )


# =========================
# HISTORY
# =========================
@app.route("/history")
def history():

    if "user" not in session:
        return redirect("/login")

    db = SessionLocal()

    user = db.query(models.User).filter_by(
        email=session["user"]
    ).first()

    reports = db.query(models.Report).filter_by(
        user_id=user.id
    ).all()

    # Convert JSON string to dict
    parsed_report = []

    for r in reports:

        try:

            parsed_result = json.loads(r.result)

        except:

            parsed_result = {}

        parsed_report.append({

            "resume": r.resume_text,
            "result": parsed_result,

        })

    db.close()

    return render_template(
        "history.html",
        reports=parsed_report
    )


# =========================
# LOGOUT
# =========================
@app.route("/logout")
def logout():

    session.clear()

    flash("Logged out successfully")

    return redirect("/login")


# =========================
# RUN APP
# =========================
if __name__ == "__main__":
    app.run(debug=True)