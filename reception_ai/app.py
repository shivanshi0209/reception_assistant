from flask import Flask, render_template, request, redirect
import csv
import json
import os

app = Flask(__name__)


# Load database
def load_kb():
    if os.path.exists("knowledge_base.json"):
        with open("knowledge_base.json") as f:
            return json.load(f)
    return {"data": []}

# Smart search
def search_kb(user_input):
    kb = load_kb()
    user_input = user_input.lower()

    best_match = None
    best_priority = -1

    for item in kb["data"]:
        keywords = item["keyword"].split("|")
        priority = int(item["priority"])

        for word in keywords:
            if word in user_input:
                if priority > best_priority:
                    best_match = item["answer"]
                    best_priority = priority

    if best_match:
        return best_match

    return "Please contact reception."

# CSV → JSON
def process_csv(file):
    data = []

    with open(file, 'r', encoding='utf-8') as f:
        reader = csv.DictReader(f)

        for row in reader:
            data.append({
                "keyword": row["keyword"],
                "answer": row["answer"],
                "priority": row["priority"]
            })

    with open("knowledge_base.json", "w") as f:
        json.dump({"data": data}, f, indent=2)

# Routes
@app.route("/")
def home():
    return redirect("/login")

@app.route("/login", methods=["GET", "POST"])
def login():
    if request.method == "POST":
        if request.form["username"] == "admin" and request.form["password"] == "1234":
            return redirect("/upload")
    return render_template("login.html")

@app.route("/upload", methods=["GET", "POST"])
def upload():
    if request.method == "POST":
        file = request.files["file"]
        file.save("data.csv")
        process_csv("data.csv")
        return redirect("/chat")
    return render_template("upload.html")

@app.route("/chat")
def chat():
    return render_template("index.html")

@app.route("/get", methods=["POST"])
def get_response():
    user_input = request.form["msg"]
    return search_kb(user_input)

if __name__ == "__main__":
    app.run(debug=True)