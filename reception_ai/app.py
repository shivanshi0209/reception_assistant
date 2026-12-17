from flask import Flask, render_template, request, redirect, jsonify
import csv
import json
import os
import qrcode
import pickle
import subprocess
from sklearn.metrics.pairwise import cosine_similarity

app = Flask(__name__)

THRESHOLD = 0.15


# =========================
# LOAD KB
# =========================
def load_kb():
    if os.path.exists("knowledge_base.json"):
        with open("knowledge_base.json", encoding="utf-8") as f:
            return json.load(f)
    return {"data": []}


# =========================
# CSV → JSON
# =========================
def process_csv(file):
    data = []

    with open(file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            q = (row.get("question") or row.get("keyword") or "").strip()
            k = (row.get("keyword") or "").strip()
            a = (row.get("answer") or "").strip()

            if q and a:
                data.append({
                    "question": q,
                    "keyword": k,
                    "answer": a,
                    "priority": int(row.get("priority", 1) or 1)
                })

    with open("knowledge_base.json", "w", encoding="utf-8") as f:
        json.dump({"data": data}, f, indent=2)

    print(f"✅ CSV PROCESSED: {len(data)} records")


# =========================
# SAVE USER QUESTIONS
# =========================
def save_user_question(question):
    file = "user_questions.csv"

    if not os.path.exists(file):
        with open(file, "w", newline='', encoding='utf-8') as f:
            writer = csv.writer(f)
            writer.writerow(["question"])

    with open(file, "a", newline='', encoding='utf-8') as f:
        writer = csv.writer(f)
        writer.writerow([question])


# =========================
# TRAINED MODEL RESPONSE
# =========================
def get_trained_response(user_input):
    if not os.path.exists("model.pkl"):
        return "⚠️ Train AI first."

    with open("model.pkl", "rb") as f:
        vectorizer, X, answers = pickle.load(f)

    user_vec = vectorizer.transform([user_input])
    similarity = cosine_similarity(user_vec, X)

    index = similarity.argmax()

    if similarity[0][index] < 0.3:
        return "I am not sure. Please contact reception."

    return answers[index]


# =========================
# SUGGESTIONS
# =========================
@app.route("/suggest")
def suggest():
    query = request.args.get("q", "").lower()
    kb = load_kb()

    suggestions = []

    for item in kb["data"]:
        if query in item["question"].lower():
            suggestions.append(item["question"])

    return jsonify({"suggestions": suggestions[:5]})


# =========================
# QR GENERATION
# =========================
def generate_qr():
    if not os.path.exists("static"):
        os.makedirs("static")

    url = "http://127.0.0.1:5000/chat"
    img = qrcode.make(url)
    img.save("static/chat_qr.png")


# =========================
# ROUTES
# =========================
@app.route("/")
def home():
    return redirect("/login")


@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "00000":
            return redirect("/upload")
    return render_template("login.html")


@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        file = request.files["file"]
        file.save("data.csv")

        # CSV → JSON
        process_csv("data.csv")

        return redirect("/train_page")

    return render_template("upload.html")


# =========================
# TRAIN PAGE
# =========================
@app.route("/train_page")
def train_page():
    return render_template("train.html")


# =========================
# TRAIN MODEL (FIXED)
# =========================
@app.route("/train_model")
def train_model_route():
    result = subprocess.run(
        ["python", "train_model.py"],
        capture_output=True,
        text=True
    )

    print("STDOUT:", result.stdout)
    print("STDERR:", result.stderr)

    if result.returncode != 0:
        return jsonify({
            "status": "error",
            "message": result.stderr
        })

    return jsonify({"status": "done"})


# =========================
# CHAT PAGE
# =========================
@app.route("/chat")
def chat():
    generate_qr()
    return render_template("index.html")


# =========================
# CHAT API
# =========================
@app.route("/get", methods=["POST"])
def get_response():
    try:
        user_input = request.form["msg"]
        save_user_question(user_input)
        return get_trained_response(user_input)
    except Exception as e:
        print("ERROR:", e)
        return "❌ Server error"


# =========================
# RUN
# =========================
if __name__ == "__main__":
    app.run(debug=True)