# 🔍 AI Output Auditor — Automated Factual Accuracy Checker

> Automatically cross-verifies AI-generated answers against Wikipedia using keyword matching and fuzzy similarity scoring — then generates a structured Excel accuracy report.

---

## 📌 Project Overview

AI language models like ChatGPT and Gemini frequently produce confident but factually incorrect answers — a phenomenon known as **AI hallucination**. This tool simulates a **Human-in-the-Loop (HITL) evaluation pipeline** that:

1. Feeds factual questions to an AI model
2. Cross-verifies each answer against **Wikipedia** (live API)
3. Scores answers as `Correct`, `Incorrect`, `Partial`, or `Unverifiable`
4. Flags all errors with an explanation
5. Exports a **color-coded Excel report** with a full summary dashboard

This mirrors the exact workflow used by AI Quality Evaluation teams at companies like Google, Meta, and Amazon — where human evaluators audit AI outputs against ground truth sources.

---

## 🎯 Key Results

| Metric | Value |
|--------|-------|
| Questions Audited | 50 |
| Categories Covered | Sports, Movies, Science, History, Geography |
| Errors Caught | 9 hallucinations flagged |
| AI Accuracy Score | 82% |
| Verification Source | Wikipedia REST API |

### Sample Errors Detected
| Q# | AI's Answer (Wrong) | Ground Truth |
|----|---------------------|--------------|
| Q03 | Federer won 21 Grand Slams | 20 |
| Q16 | Highest-grossing film = Avengers: Endgame | Avatar |
| Q20 | Parasite is a Japanese film | South Korean |
| Q26 | Most abundant gas = Oxygen | Nitrogen |
| Q34 | First man on Moon = Buzz Aldrin | Neil Armstrong |
| Q41 | Capital of Australia = Sydney | Canberra |
| Q49 | Capital of Brazil = Rio de Janeiro | Brasília |

---

## 🛠️ Tech Stack

| Tool | Purpose |
|------|---------|
| Python 3.10+ | Core language |
| Wikipedia REST API | Ground truth verification source |
| RapidFuzz | Fuzzy string matching for partial answers |
| Pandas | Data processing and structuring |
| OpenPyXL | Excel report generation with formatting |
| Requests | HTTP calls to Wikipedia API |

---

## 📁 Project Structure

```
ai_auditor/
│
├── main.py          # Entry point — runs the full audit pipeline
├── questions.py     # 50 factual questions + simulated AI answers
├── verifier.py      # Wikipedia API fetcher + fuzzy matching engine
├── reporter.py      # Excel report generator (3 sheets, color-coded)
├── README.md        # You are here

```

---

## ⚙️ How It Works

```
┌─────────────────────┐
│   50 Factual Q&A    │  ← questions.py
│  (AI answers fed in)│
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Wikipedia API Call │  ← verifier.py
│  per question       │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Keyword Match      │
│  + Fuzzy Scoring    │  ← RapidFuzz
│  → Verdict assigned │
└────────┬────────────┘
         │
         ▼
┌─────────────────────┐
│  Excel Report       │  ← reporter.py
│  3 sheets generated │
│  Color-coded output │
└─────────────────────┘
```

### Verdict Logic
- **Correct** — AI answer contains a keyword verified in Wikipedia
- **Incorrect** — Wikipedia confirms a different answer than what AI said
- **Partial** — High fuzzy similarity (≥72%) but no exact keyword match
- **Unverifiable** — Wikipedia returned no content for the query

---

## 📊 Excel Report — 3 Sheets

**Sheet 1 — Full Results**
All 50 questions with verdict, confidence score, matched keyword, auditor notes, and Wikipedia snippet. Color-coded: green (correct), red (incorrect), yellow (partial).

**Sheet 2 — Summary Dashboard**
Overall accuracy score, per-category breakdown table, and a color-coded accuracy indicator (green ≥80%, yellow ≥60%, red below).

**Sheet 3 — Flagged Errors**
Only the incorrect/partial answers isolated for review — ready to hand off to a human reviewer or export for reporting.

---

## 🚀 How to Run

**1. Clone the repository**
```bash
git clone https://github.com/YOUR_USERNAME/ai-output-auditor.git
cd ai-output-auditor
```

**2. Install dependencies**
```bash
pip install -r requirements.txt
```

**3. Run the auditor**
```bash
python main.py
```

**4. Open the report**

`AI_Audit_Report.xlsx` will appear in the project folder.

---

## 📦 Requirements

```
requests
rapidfuzz
pandas
openpyxl
```

Install all at once:
```bash
pip install requests rapidfuzz pandas openpyxl
```

---

## 💡 Real-World Relevance

This project directly mirrors how AI evaluation teams operate:

- **Google HITL (Human-in-the-Loop)** — human raters evaluate AI outputs against trusted sources
- **RLHF pipelines** — reinforcement learning from human feedback requires ground-truth comparison
- **AI red-teaming** — probing models for hallucinations and factual errors at scale

By automating this comparison with a scoring engine and structured report, this tool demonstrates the core skill set required for **AI Quality Analyst**, **Data Annotator**, and **AI Evaluation Engineer** roles.

---

## 🔮 Future Improvements

- [ ] Plug in real ChatGPT / Gemini API calls instead of simulated answers
- [ ] Add Google Knowledge Graph API as a second verification source
- [ ] Add IMDb API for movie/entertainment questions
- [ ] Build a web dashboard (Flask/Streamlit) for live auditing
- [ ] Add confidence intervals and statistical accuracy reporting

---

## 👤 Author

**Shubham Thakur**
- 
- GitHub: [github.com/agastya793](#)
- Email: shubhamthakur8721293@gmail.com

---


