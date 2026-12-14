# NLP Question Paper Generator

A Python-based NLP project using spaCy to analyze previous year question papers, identify frequently repeated and similar questions, and automatically generate a new question paper in PDF format.

## Features
- Extract questions from multiple PDFs.
- Detect repeated and similar questions using spaCy.
- Count question repetitions.
- Generate a new question paper in PDF format.

## Technologies
- Python
- spaCy
- PyMuPDF
- ReportLab

## Installation

```bash
git clone https://github.com/shalahthaikkadan/NLP-Question-Paper-Generator.git
cd NLP-Question-Paper-Generator
python -m venv venv
```

```powershell
.\venv\Scripts\Activate.ps1
```

```bash
pip install -r requirements.txt
python -m spacy download en_core_web_md
```

## Usage

1. Add previous year PDFs to `input_papers/`.
2. Run:

```bash
python main.py
```

3. Find the generated question paper in `output/`.

