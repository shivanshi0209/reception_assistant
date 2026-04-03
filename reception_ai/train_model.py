import json
import pickle
import os
from sklearn.feature_extraction.text import TfidfVectorizer



# Check file exists
if not os.path.exists("knowledge_base.json"):
    print(" knowledge_base.json not found")
    exit()

# Load data
with open("knowledge_base.json", encoding="utf-8") as f:
    kb = json.load(f)

data = kb.get("data", [])

if not data:
    print(" No data found in knowledge base")
    exit()

questions = []
answers = []

for item in data:
    q = item.get("question", "").strip()
    a = item.get("answer", "").strip()

    if q and a:   # ignore empty rows
        questions.append(q)
        answers.append(a)

# Final check
if not questions:
    print(" No valid training data")
    exit()

# Train model
vectorizer = TfidfVectorizer()
X = vectorizer.fit_transform(questions)

# Save model
with open("model.pkl", "wb") as f:
    pickle.dump((vectorizer, X, answers), f)

print(f" AI TRAINED on {len(questions)} samples")