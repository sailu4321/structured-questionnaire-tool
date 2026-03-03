# app/routes.py

from io import BytesIO
import os
from flask import Blueprint, render_template, request, redirect, session, send_file
from werkzeug.security import generate_password_hash, check_password_hash
from docx import Document
from .database import db
from .models import User, Questionnaire, ReferenceDocument, Answer
from .rag import build_index, retrieve
from .generator import generate_answer
from .utils import parse_questions, chunk_text, calculate_coverage

main = Blueprint("main", __name__)


# -------------------------
# Home
# -------------------------
@main.route("/")
def home():
    return render_template("index.html")


# -------------------------
# Signup
# -------------------------
@main.route("/signup", methods=["GET", "POST"])
def signup():
    if request.method == "POST":
        email = request.form["email"]
        password = generate_password_hash(request.form["password"])

        if User.query.filter_by(email=email).first():
            return "User already exists"

        user = User(email=email, password=password)
        db.session.add(user)
        db.session.commit()

        return redirect("/login")

    return render_template("signup.html")


# -------------------------
# Login
# -------------------------
@main.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        email = request.form["email"]
        password = request.form["password"]

        user = User.query.filter_by(email=email).first()

        if user and check_password_hash(user.password, password):
            session["user_id"] = user.id
            return redirect("/dashboard")

        return "Invalid credentials"

    return render_template("login.html")


# -------------------------
# Logout
# -------------------------
@main.route("/logout")
def logout():
    session.clear()
    return redirect("/")


# -------------------------
# Dashboard
# -------------------------
@main.route("/dashboard")
def dashboard():
    if "user_id" not in session:
        return redirect("/login")

    questionnaires = Questionnaire.query.filter_by(
        user_id=session["user_id"]
    ).all()

    return render_template("dashboard.html", questionnaires=questionnaires)


# -------------------------
# Upload Questionnaire
# -------------------------
@main.route("/upload-questionnaire", methods=["POST"])
def upload_questionnaire():
    if "user_id" not in session:
        return redirect("/login")

    file = request.files.get("file")

    if not file or file.filename == "":
        return redirect("/dashboard")

    unique_name = f"q_{session['user_id']}_{file.filename}"
    path = os.path.join("app/uploads", unique_name)

    file.save(path)

    q = Questionnaire(
        filename=path,
        user_id=session["user_id"]
    )

    db.session.add(q)
    db.session.commit()

    return redirect("/dashboard")


# -------------------------
# Upload Reference
# -------------------------
@main.route("/upload-reference", methods=["POST"])
def upload_reference():
    if "user_id" not in session:
        return redirect("/login")

    file = request.files.get("file")

    if not file or file.filename == "":
        return redirect("/dashboard")

    unique_name = f"ref_{session['user_id']}_{file.filename}"
    path = os.path.join("app/uploads", unique_name)

    file.save(path)

    ref = ReferenceDocument(
        filename=path,
        user_id=session["user_id"]
    )

    db.session.add(ref)
    db.session.commit()

    return redirect("/dashboard")


# -------------------------
# Generate Answers
# -------------------------
@main.route("/generate/<int:q_id>")
def generate(q_id):
    if "user_id" not in session:
        return redirect("/login")

    questionnaire = Questionnaire.query.filter_by(
        id=q_id,
        user_id=session["user_id"]
    ).first()

    if not questionnaire:
        return "Invalid questionnaire ID"

    if not os.path.exists(questionnaire.filename):
        return "Questionnaire file not found"

    with open(questionnaire.filename, "r", encoding="utf-8") as f:
        text = f.read()

    questions = parse_questions(text)

    if not questions:
        return redirect(f"/review/{q_id}")

    refs = ReferenceDocument.query.filter_by(
        user_id=session["user_id"]
    ).all()

    chunks = []
    for r in refs:
        if os.path.exists(r.filename):
            with open(r.filename, "r", encoding="utf-8") as f:
                chunks.extend(chunk_text(f.read()))

    index, embeddings = build_index(chunks)

    Answer.query.filter_by(questionnaire_id=q_id).delete()
    db.session.commit()

    for question in questions:

        retrieved_chunks, confidence = retrieve(
            question, chunks, index, embeddings
        )

        if not retrieved_chunks:
            answer_text = "Not found in references."
            citation = "N/A"
            evidence = ""
        else:
            answer_text = generate_answer(question, retrieved_chunks)

            if "Not found in references" in answer_text:
                citation = "N/A"
            else:
                citation = "Reference Document"

            evidence = retrieved_chunks[0][:300]

        ans = Answer(
            question=question,
            answer=answer_text,
            citation=citation,
            confidence=confidence,
            evidence=evidence,
            questionnaire_id=q_id
        )

        db.session.add(ans)

    db.session.commit()

    return redirect(f"/review/{q_id}")


# -------------------------
# Review Page
# -------------------------
@main.route("/review/<int:q_id>")
def review(q_id):
    if "user_id" not in session:
        return redirect("/login")

    answers = Answer.query.filter_by(
        questionnaire_id=q_id
    ).all()

    coverage = calculate_coverage(answers)

    return render_template(
        "results.html",
        answers=answers,
        q_id=q_id,
        coverage=coverage
    )


# -------------------------
# Edit Answer
# -------------------------
@main.route("/edit/<int:ans_id>", methods=["POST"])
def edit(ans_id):
    ans = Answer.query.get(ans_id)
    if not ans:
        return redirect("/dashboard")

    ans.answer = request.form["answer"]
    db.session.commit()

    return redirect(request.referrer)


# -------------------------
# Export Document
# -------------------------
@main.route("/export/<int:q_id>")
def export(q_id):
    if "user_id" not in session:
        return redirect("/login")

    answers = Answer.query.filter_by(
        questionnaire_id=q_id
    ).all()

    doc = Document()

    for ans in answers:
        doc.add_paragraph(f"Q: {ans.question}")
        doc.add_paragraph(f"A: {ans.answer}")
        doc.add_paragraph(f"Citation: {ans.citation}")
        doc.add_paragraph(f"Confidence: {round(ans.confidence * 100, 2)}%")
        doc.add_paragraph("")

    file_stream = BytesIO()
    doc.save(file_stream)
    file_stream.seek(0)

    return send_file(
        file_stream,
        as_attachment=True,
        download_name=f"output_{q_id}.docx",
        mimetype="application/vnd.openxmlformats-officedocument.wordprocessingml.document"
    )