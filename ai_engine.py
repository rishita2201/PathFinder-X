import pickle
import json
import PyPDF2
import docx
from roadmaps import generate_roadmap

model = pickle.load(open("career_model.pkl", "rb"))
vectorizer = pickle.load(open("vectorizer.pkl", "rb"))

with open("industry_trends.json") as f:
    industry_trends = json.load(f)

career_skills = {
    "Data Scientist": ["python","statistics","machine learning","sql"],
    "AI Engineer": ["python","deep learning","neural networks","math"],
    "Web Developer": ["html","css","javascript","react"],
    "Cybersecurity Analyst": ["networking","linux","security","python"],
    "Cloud Engineer": ["aws","docker","kubernetes","linux"],
    "Software Developer": ["java","python","dsa","oop","git"],
    "DevOps Engineer": ["docker","kubernetes","ci/cd","linux","python"]
}


# ================= FILE EXTRACTION =================

def extract_text(file):
    text = ""

    if file.filename.endswith(".pdf"):
        reader = PyPDF2.PdfReader(file)
        for page in reader.pages:
            if page.extract_text():
                text += page.extract_text().lower()

    elif file.filename.endswith(".docx"):
        doc = docx.Document(file)
        for para in doc.paragraphs:
            text += para.text.lower()

    return text


# ================= STUDENT MODE =================

def analyze_student(text):

    vec = vectorizer.transform([text])
    probs = model.predict_proba(vec)[0]
    careers = model.classes_

    ranked = sorted(
        [(career, p * industry_trends.get(career, 1.0))
         for career, p in zip(careers, probs)],
        key=lambda x: x[1],
        reverse=True
    )[:3]

    results = []

    for career, score in ranked:

        required = career_skills.get(career, [])
        matched = [s for s in required if s in text]
        missing = [s for s in required if s not in text]

        coverage = round((len(matched)/len(required))*100,2) if required else 0

        explanation = (
            f"Fully aligned with {career}. Industry-ready."
            if coverage == 100 else
            f"Strong base for {career}. Improve {', '.join(missing)}."
            if coverage >= 70 else
            f"Needs development in {', '.join(missing)}."
        )

        results.append({
            "career": career,
            "confidence": round(score*100,2),
            "coverage": coverage,
            "missing": missing,
            "roadmap": generate_roadmap(missing),
            "explanation": explanation
        })

    resume_score = round(sum(r["coverage"] for r in results)/len(results),2)

    return {
        "mode": "student",
        "resume_score": resume_score,
        "results": results
    }


# ================= INSTITUTION MODE =================

def analyze_curriculum(text):

    industry_pool = set(skill for v in career_skills.values() for skill in v)

    matched = [s for s in industry_pool if s in text]
    missing = [s for s in industry_pool if s not in text]

    relevance = round((len(matched)/len(industry_pool))*100,2)

    recommendations = [
        f"Add practical module on {s}" for s in missing[:5]
    ]

    return {
        "mode": "institution",
        "industry_relevance_score": relevance,
        "matched_skills": matched,
        "missing_skills": missing,
        "recommendations": recommendations
    }