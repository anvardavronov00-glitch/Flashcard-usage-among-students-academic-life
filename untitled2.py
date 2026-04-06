import streamlit as st
import json
from datetime import datetime
import sys
import os

# ---------------- DATA ----------------
version_float = 1.1

questions = [
    {"q": "How often do you use flashcards when preparing for a test or exam?",
     "opts": [("Every single day", 0), ("Several times a week", 1), ("Once a week or so", 2), ("Only when I feel panicked about an exam", 3), ("I basically never use them", 4)]},
    {"q": "When you look at a flashcard, do you genuinely try to recall the answer before flipping it or do you just flip straight away?",
     "opts": [("I always try to recall first", 0), ("I usually do", 1), ("About half the time", 2), ("Honestly, I mostly just flip it", 3), ("I always flip straight away", 4)]},
    {"q": "After finishing a flashcard session, how much of the material do you feel like you actually remember?",
     "opts": [("Almost all of it", 0), ("Most of it", 1), ("Roughly half", 2), ("Not that much", 3), ("Very little, it fades fast", 4)]},
    {"q": "How many flashcards do you typically go through in one sitting?",
     "opts": [("More than 80", 0), ("40 to 80", 1), ("15 to 39", 2), ("Fewer than 15", 3), ("I do not really count, I stop whenever", 4)]},
    {"q": "Do you space out your reviews, coming back to the same card after a day, a few days, or a week, rather than cramming everything in one go?",
     "opts": [("Yes, I do this regularly", 0), ("Yes, but not very consistently", 1), ("I have tried it but I keep forgetting", 2), ("Not really, I just do all the cards at once", 3), ("No, never", 4)]},
    {"q": "How often do you actually follow through on your planned flashcard reviews without skipping them?",
     "opts": [("Almost always", 0), ("More often than not", 1), ("About half the time", 2), ("I skip more sessions than I keep", 3), ("I do not really have a plan for this", 4)]},
    {"q": "If you have gone through all your flashcards before an exam, how confident do you feel walking in?",
     "opts": [("Very confident", 0), ("Fairly confident", 1), ("A bit better than without them", 2), ("Not really more confident", 3), ("Honestly, no different", 4)]},
    {"q": "Do you genuinely believe that regular flashcard review helps things stick in your memory long-term?",
     "opts": [("Absolutely yes", 0), ("I think so", 1), ("I am not sure", 2), ("Probably not much", 3), ("No, I do not think so", 4)]},
    {"q": "When you get a card wrong and review it again later, does your recall of it tend to improve?",
     "opts": [("Yes, almost always", 0), ("Usually yes", 1), ("Sometimes", 2), ("Rarely", 3), ("No, I keep getting the same ones wrong", 4)]},
    {"q": "Do you ever go back over flashcards from previous weeks or topics, not just what you are studying right now?",
     "opts": [("Yes, regularly", 0), ("Sometimes when I remember", 1), ("Only just before exams", 2), ("Very rarely", 3), ("Never, I only focus on what is current", 4)]},
    {"q": "When you see a card you have already reviewed many times, how quickly does the answer come to you?",
     "opts": [("Instantly", 0), ("Pretty quickly", 1), ("Takes me a moment", 2), ("I still have to think quite hard", 3), ("I often still cannot get it", 4)]},
    {"q": "How often does the number of cards waiting in your queue put you off studying altogether?",
     "opts": [("Rarely or never", 0), ("Occasionally", 1), ("Fairly often", 2), ("Very often", 3), ("It regularly stops me from starting", 4)]},
    {"q": "How do you feel after finishing a full set of flashcard reviews?",
     "opts": [("Genuinely satisfied, it feels productive", 0), ("Generally good", 1), ("Neutral", 2), ("Not particularly satisfied", 3), ("Like it was not really worth the time", 4)]},
    {"q": "Do you think actively trying to recall an answer, rather than just re-reading your notes, is a more effective way to learn?",
     "opts": [("Strongly agree", 0), ("Agree", 1), ("Not sure either way", 2), ("Disagree", 3), ("Strongly disagree", 4)]},
    {"q": "If a classmate told you they were struggling to remember material before an exam, how likely are you to suggest they try flashcard-based active recall?",
     "opts": [("Very likely, it would be one of the first things I suggest", 0), ("Probably yes", 1), ("Maybe, depending on what they need", 2), ("Probably not", 3), ("No, I would not recommend it", 4)]},
]

psych_states = {
    "Very High Engagement — Excellent Recall": (0, 10),
    "Good Engagement — Solid Recall": (11, 22),
    "Moderate Engagement — Mixed Results": (23, 34),
    "Low Engagement — Weak Recall": (35, 45),
    "Minimal Engagement — Poor Retention": (46, 55),
    "No Meaningful Flashcard Use": (56, 200),
}

# ---------------- HELPERS ----------------
def validate_name(name: str) -> bool:
    return len(name.strip()) > 0 and not any(c.isdigit() for c in name)

def validate_dob(dob: str) -> bool:
    try:
        datetime.strptime(dob, "%Y-%m-%d")
        return True
    except:
        return False

def interpret_score(score: int) -> str:
    for state, (low, high) in psych_states.items():
        if low <= score <= high:
            return state
    return "Unknown"

def save_json(filename: str, data: dict):
    with open(filename, "w", encoding="utf-8") as f:
        json.dump(data, f, indent=2)

# ---------------- STREAMLIT APP ----------------
st.set_page_config(page_title="Student Flashcard Survey")
st.title("📝 Student Flashcard & Active Recall Survey")

st.info("Please fill out your details and answer all questions honestly.")

# --- User Info ---
name = st.text_input("Given Name")
surname = st.text_input("Surname")
dob = st.text_input("Date of Birth (YYYY-MM-DD)")
sid = st.text_input("Student ID (digits only)")

# --- Start Survey ---
if st.button("Start Survey"):

    # Validate inputs
    errors = []
    if not validate_name(name):
        errors.append("Invalid given name.")
    if not validate_name(surname):
        errors.append("Invalid surname.")
    if not validate_dob(dob):
        errors.append("Invalid date of birth format. Use YYYY-MM-DD.")
    if not sid.isdigit():
        errors.append("Student ID must be digits only.")

    if errors:
        for e in errors:
            st.error(e)
    else:
        st.success("All inputs are valid. Proceed to answer the questions below.")

        total_score = 0
        answers = []

        for idx, q in enumerate(questions):
            opt_labels = [opt[0] for opt in q["opts"]]
            choice = st.selectbox(f"Q{idx+1}. {q['q']}", opt_labels, key=f"q{idx}")
            score = next(score for label, score in q["opts"] if label == choice)
            total_score += score
            answers.append({
                "question": q["q"],
                "selected_option": choice,
                "score": score
            })

        status = interpret_score(total_score)

        st.markdown(f"## ✅ Your Result: {status}")
        st.markdown(f"**Total Score:** {total_score}")

        # Save results to JSON
        record = {
            "name": name,
            "surname": surname,
            "dob": dob,
            "student_id": sid,
            "total_score": total_score,
            "result": status,
            "answers": answers,
            "version": version_float
        }

        json_filename = f"{sid}_result.json"
        save_json(json_filename, record)

        st.success(f"Your results are saved as {json_filename}")
        st.download_button("Download your result JSON", json.dumps(record, indent=2), file_name=json_filename)
