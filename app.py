from flask import Flask, request, render_template
import requests
import re

from reportlab.platypus import SimpleDocTemplate, Paragraph
from reportlab.lib.styles import getSampleStyleSheet

app = Flask(__name__)

from reportlab.platypus import SimpleDocTemplate, Paragraph, Spacer

def create_pdf(grouped, book_title):
    doc = SimpleDocTemplate("glossary.pdf")
    styles = getSampleStyleSheet()

    content = []

    # Title
    content.append(Paragraph(f"<b>Glossary for: {book_title}</b>", styles["Title"]))
    content.append(Spacer(1, 20))

    # Alphabet sections
    for letter in sorted(grouped.keys()):
        content.append(Paragraph(f"<b>{letter}</b>", styles["Heading2"]))
        content.append(Spacer(1, 10))

        for item in grouped[letter]:
            content.append(Paragraph(item, styles["Normal"]))
            content.append(Spacer(1, 5))

        content.append(Spacer(1, 10))

    doc.build(content)

common_words = [
    "the", "is", "and", "a", "to", "of", "in", "it", "was",
    "i", "you", "he", "she", "they", "we",
    "this", "that", "these", "those",
    "today", "tomorrow", "yesterday",
    "very", "really", "just", "also",
    "have", "has", "had", "make", "made"
]

def get_definition(word):
    url = f"https://api.dictionaryapi.dev/api/v2/entries/en/{word}"
    response = requests.get(url)
    
    if response.status_code == 200:
        data = response.json()
        try:
            return data[0]["meanings"][0]["definitions"][0]["definition"]
        except:
            return "No definition found"
    else:
        return "No definition found"

@app.route("/", methods=["GET", "POST"])
def home():
    
    
    if request.method == "POST":
        book_title = request.form.get("book_title", "")
        text = request.form["text"]
        
        words = re.findall(r'\b[a-zA-Z]+\b', text.lower())
        
        filtered = []
        for word in words:
            if word not in common_words and len(word) > 4 and word not in filtered:
                filtered.append(word)
        
        filtered.sort()
        
        grouped = {}
        for word in filtered:
            first_letter = word[0].upper()
            if first_letter not in grouped:
                grouped[first_letter] = []

            definition = get_definition(word)
            grouped[first_letter].append(f"<b>{word}</b> — {definition}")

        create_pdf(grouped, book_title)
        
        output = "<h2>Glossary</h2><ul>"

        return render_template("index.html", grouped=grouped)

if __name__ == "__main__":
    app.run(debug=True)