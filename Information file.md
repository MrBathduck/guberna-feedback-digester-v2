# 🎯 Project Objective

I want to build a system that analyzes feedback collected from Microsoft Forms after events. The goal is to automatically synthesize participant responses into:

- Key insights and recurring themes
- Satisfaction scores and sentiment trends
- Strengths, weaknesses, and improvement suggestions
- A short executive summary that I can reuse in wrap-up emails or reports

---

## 📥 Input Format

**Microsoft Forms Data Structure:**
- Export format: Excel (.xlsx) or CSV
- Each row = one participant response
- Each column = one question

**Typical Question Types:**
- Rating of event (1–5 scale)
- Satisfaction with venue, content, speakers
- Open text: "What could be improved?"
- Open text: "What did you like most?"
- Binary: "Would you recommend?" (Yes/No)

---

## ⚙️ Core Processing Requirements

**Claude Code must:**
1. Load and parse Excel/CSV files
2. Identify question types (rating, multiple-choice, open text)
3. Group and summarize open-text answers into themes
4. Calculate satisfaction metrics (averages, % positive/negative)


---

## 📌 Microsoft Forms Export Behavior

| Aspect | What Claude Needs to Know |
|--------|---------------------------|
| **Structure** | Export is a table, one row per respondent |
| **Question logic** | Column names include the full question text |
| **Types** | Some questions are multiple choice, ratings, or free text |
| **Notes** | Forms doesn't group responses by theme — that's our job |
| **Limitations** | No built-in sentiment or clustering — Claude must infer |
| **Privacy** | Sometimes names/emails are included — may need anonymization |

---

## 🧾 Microsoft Forms Question Types Reference

Microsoft Forms can include the following question types. When exported to Excel or CSV, each becomes a separate column, sometimes with extra sub-columns:

| Question Type | How it appears in the export | Notes for Claude Code |
|--------------|-------------------------------|----------------------|
| **Choice (Single select)** | One column with selected answer | Often used for satisfaction categories, roles, yes/no, etc. |
| **Choice (Multiple select)** | Multiple columns (one per option) or semicolon-separated list | Split responses and aggregate selection frequency |
| **Rating (1–5 or 1–10)** | Numeric values | Average, distribution visualization, satisfaction metric |
| **Likert scale** | One group of columns (one per statement) | Each column is a statement with options like Agree/Neutral/Disagree |
| **Yes/No** | Single column with Yes/No or TRUE/FALSE | Boolean — useful for satisfaction or recommendation rate |
| **Text (short answer)** | Single column containing short free text | Often names, email, titles, or quick opinions |
| **Text (long answer)** | Long qualitative comments — sometimes multi-paragraph | Requires thematic analysis, clustering, sentiment, summarization |
| **Net Promoter Score (NPS)** | Number between 0–10 | Use formula: %Promoters - %Detractors |
| **Date** | Standard date format (YYYY-MM-DD) | Useful for attendance, availability, follow-ups |
| **Ranking** | Semicolon-separated list or multiple columns | Interpret ranking positions |
| **File upload** | File name or OneDrive link | Can reference attachments, but Claude can't access files directly |
| **Signature** | Often image file or blank value | Usually irrelevant for analysis |
| **Email or personal details** | Exported exactly as typed | Claude may need to anonymize personal data |

---

## 🎯 Data Processing Tasks

**Claude Code should be prepared to:**
- ✅ Identify question type from the data (even if not manually labeled)
- ✅ Separate quantitative from qualitative data
- ✅ Generate summary stats (averages, percentages)
- ✅ Extract recurring keywords
- ✅ Highlight strong quotes and improvement ideas
- ✅ Produce a structured insights report

---

## 🎤 Speaker-Specific Evaluation Questions

Some evaluation questions refer to specific speakers, typically formatted as:
- "Sustainability Reporting (Francis Boels & Sofie Boddez)"
- "De kwaliteit van het debat"
- "Praktijkgetuigenis auditcomité (Philip Maeyaert)"

**Parsing Rules:**
- **Session title** = everything before parentheses
- **Speakers** = any name(s) inside parentheses

**Requirements:**
- Claude Code must automatically detect and tag speaker names separately from session topics
- Enables filtering, per-speaker reporting, or combining all feedback for a specific speaker
- **User must be able to edit speaker tags manually**

---

## 📊 Output Visualization Requirements

### Rating-Based Questions (Likert/1–5 Scale)
Expected output should resemble Microsoft Forms-style charts:

**Horizontal Stacked Bars:**
- One bar per session or speaker
- Segmented by rating categories (e.g., Zwak, Minder goed, Goed, Zeer goed, Uitstekend)
- Percentage distribution across categories
- Values sum to 100%

### Binary Questions (Yes/No)
**Donut/Pie Chart Style:**
- Percentage split (e.g., 58% Nee, 42% Ja)
- Output can be structured Markdown or table format
- Easily exportable to PowerPoint or Excel

---

## 🎨 Visual Design Specifications

### 1️⃣ Linear Stacked Bar Charts (Likert Ratings)

**Use Case:** Rating multiple sessions/speakers

**Visual Characteristics:**
- Horizontal bars, fully stretched to 100% width
- Segmented by rating options (Zwak, Minder, Goed, Zeer goed, Uitstekend)
- Multiple bars stacked vertically to compare sessions or speakers

**Color Scheme (Consistent):**
- Zwak → 🔴 Muted red
- Minder goed → 🧡 Orange
- Goed → ⚪ Light grey
- Zeer goed → 🔵 Light blue
- Uitstekend → 🔷 Bright blue

**Data Representation:**
- Percentages visually implied by segment width
- Segments must sum to 100%

---

### 2️⃣ Donut/Pie Charts (Yes/No, Frequency Questions)

**Use Case:** Comparing 2–5 choices

**Visual Characteristics:**
- Circular donut layout, clean and minimal
- Percentages appear directly on segments (e.g., 33%, 50%)
- Legend on left side with color dots + labels
- Counts shown next to labels (e.g., "Ja: 6")

**Color Scheme:**
- Ja → Blue (#6A8AFF)
- Neen → Magenta/Pink (#D7266E)
- Helemaal niet → Purple
- Een beetje → Pink
- Voldoende → Teal/Grey
- Veel → Teal
- Heel veel → Green

---

### 3️⃣ Open Text Responses (Comments/Explanations)

**Use Case:** Qualitative feedback questions

**Visual Characteristics:**
- No chart — text-based display
- Total response count shown (e.g., "7 Antwoorden")
- Recent responses in quotation style
- Comments truncated with ellipses (…)
- Clean, spacious typography (Segoe UI-like)
- Neutral grey text
- Quotes in subtle grey text blocks (no border)

---

## 🧭 General UX Design Principles

| Principle | Description |
|-----------|-------------|
| **Minimalist** | No borders or heavy dividers—content separation via spacing |
| **Readable** | Soft fonts, light backgrounds, no clutter |
| **Color-coded** | Colors carry meaning (consistent across charts) |
| **Responsive** | Layout adapts well to desktop, tablet, and mobile |
| **Speaker-aware** | If speakers' names appear in questions, they are visually part of the session title |

---

## 🎤 Speaker Display Format

When sessions include speaker names, Microsoft Forms presents it like this:
> "Sustainability Reporting (Francis Boels & Sofie Boddez)"

**To replicate this:**
- Session title remains plain
- Speakers extracted and formatted separately (or as meta-info in exports)

**Preferred AI Output Format:**

```markdown
📘 Session: Sustainability Reporting
🎤 Speakers: Francis Boels & Sofie Boddez

| Rating Category | % |
|------------------|----|
| Zwak             | 5% |
| Minder goed      | 10% |
| Goed             | 30% |
| Zeer goed        | 40% |
| Uitstekend       | 15% |
```