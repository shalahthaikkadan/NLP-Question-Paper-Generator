
import spacy
import fitz
import re
from pathlib import Path
from reportlab.lib.pagesizes import A4
from reportlab.pdfgen import canvas

# SETTINGS
nlp = spacy.load("en_core_web_md")

INPUT = Path("input_papers")
OUTPUT = Path("output")
TOP_N = 20
THRESHOLD = 0.82

OUTPUT.mkdir(exist_ok=True)


# 1. EXTRACT QUESTIONS FROM PDF
def extract_questions(pdf_path):

    pdf = fitz.open(pdf_path)
    text = "\n".join(page.get_text() for page in pdf)
    pdf.close()

    questions = []
    current = ""

    for line in text.splitlines():

        line = re.sub(r"\s+", " ", line).strip()

        if not line:
            continue

        match = re.match(
            r"^(?:Q(?:uestion)?\s*)?\d{1,2}\s*[.):\-]\s*(.+)",
            line,
            re.I
        )

        if match:
            if current:
                questions.append(current)

            current = match.group(1)

        elif current:
            current += " " + line

        elif "?" in line:
            questions.append(line)

    if current:
        questions.append(current)

    return [
        q.strip() for q in questions
        if len(q.split()) >= 2
    ]


# 2. COMPARE SIMILAR QUESTIONS
def find_repeated_questions(all_questions):

    groups = []

    for question, source in all_questions:

        doc = nlp(question)
        found = False

        for group in groups:

            similarity = doc.similarity(group["doc"])

            if similarity >= THRESHOLD:

                group["count"] += 1
                group["sources"].add(source)
                found = True
                break

        if not found:

            groups.append({
                "question": question,
                "doc": doc,
                "count": 1,
                "sources": {source}
            })

    return groups


# 3. GENERATE NEW QUESTION PAPER PDF
def generate_pdf(groups):

    groups.sort(
        key=lambda x: x["count"],
        reverse=True
    )

    selected = groups[:TOP_N]

    file_path = OUTPUT / "Generated_Question_Paper.pdf"

    pdf = canvas.Canvas(str(file_path), pagesize=A4)

    width, height = A4
    y = height - 60

    pdf.setFont("Helvetica-Bold", 16)
    pdf.drawCentredString(
        width / 2, y,
        "GENERATED QUESTION PAPER"
    )

    y -= 50

    for i, group in enumerate(selected, 1):

        if y < 65:
            pdf.showPage()
            y = height - 60

        pdf.setFont("Helvetica", 11)

        question = f"{i}. {group['question']}"

        words = question.split()
        line = ""

        for word in words:

            if len(line + word) > 85:

                pdf.drawString(50, y, line)
                y -= 17
                line = ""

            line += word + " "

        if line:
            pdf.drawString(50, y, line)
            y -= 20

        pdf.setFont("Helvetica-Oblique", 9)
        pdf.drawString(
            65, y,
            f"Repeated: {group['count']} times"
        )

        y -= 30

    pdf.save()

    print("PDF Generated:", file_path)


# 4. MAIN PROGRAM
all_questions = []

for file in INPUT.glob("*.pdf"):

    print("Reading:", file.name)

    questions = extract_questions(file)

    for question in questions:
        all_questions.append((question, file.name))


print("\nTotal questions:", len(all_questions))

groups = find_repeated_questions(all_questions)

print("\nRepeated Questions:")

for group in sorted(
    groups,
    key=lambda x: x["count"],
    reverse=True
):

    print(
        group["question"],
        "->",
        group["count"],
        "times"
    )

if groups:
    generate_pdf(groups)
else:
    print("No questions found. Check your PDF files.")
