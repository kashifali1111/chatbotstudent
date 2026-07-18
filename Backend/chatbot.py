import os
import re
import string

import pandas as pd
import nltk
from nltk.tokenize import word_tokenize
from nltk.corpus import stopwords

from sklearn.feature_extraction.text import TfidfVectorizer
from sklearn.metrics.pairwise import cosine_similarity

# ---------------------------------------------------------------------------
# NLTK setup
# ---------------------------------------------------------------------------
# Downloads are wrapped so the app doesn't crash if the resource already
# exists or if there's a transient network hiccup (quiet + guarded).
def _ensure_nltk_resource(resource_id, download_name):
    try:
        nltk.data.find(resource_id)
    except LookupError:
        nltk.download(download_name, quiet=True)

_ensure_nltk_resource("tokenizers/punkt", "punkt")
_ensure_nltk_resource("tokenizers/punkt_tab", "punkt_tab")
_ensure_nltk_resource("corpora/stopwords", "stopwords")

STOP_WORDS = set(stopwords.words("english"))

# ---------------------------------------------------------------------------
# Load & prepare data
# ---------------------------------------------------------------------------
DATA_PATH = os.path.join(os.path.dirname(os.path.abspath(__file__)), "data", "student_support_dataset.csv")
df = pd.read_csv(DATA_PATH, encoding="utf-8-sig")
df.columns = [c.strip() for c in df.columns]


def preprocess_text(text: str) -> str:
    """Lowercase, strip punctuation, tokenize, and drop stopwords.

    NOTE: the original version computed `stop_words` but never actually
    filtered them out of the tokenized text -- that bug is fixed here.
    """
    text = text.lower()
    text = text.translate(str.maketrans("", "", string.punctuation))

    try:
        words = word_tokenize(text)
    except LookupError:
        # Fallback tokenizer in case punkt data is unavailable at runtime.
        words = text.split()

    words = [w for w in words if w not in STOP_WORDS]
    return " ".join(words)


df["Processed_Question"] = df["Question"].apply(preprocess_text)

vectorizer = TfidfVectorizer(
    lowercase=False,
    ngram_range=(1, 3),
    sublinear_tf=True,
    norm="l2",
)

question_vectors = vectorizer.fit_transform(df["Processed_Question"])

# ---------------------------------------------------------------------------
# Small talk handling (greetings, thanks, farewells) so the bot doesn't
# just say "I don't know" to normal conversational openers.
# ---------------------------------------------------------------------------
GREETING_PATTERNS = re.compile(r"^\s*(hi|hii|hey|hello|yo|good\s?morning|good\s?afternoon|good\s?evening)[\s!.?]*$", re.I)
THANKS_PATTERNS = re.compile(r"\b(thanks|thank you|thankyou|thx|ty)\b", re.I)
BYE_PATTERNS = re.compile(r"^\s*(bye|goodbye|see you|see ya|cya)[\s!.?]*$", re.I)
WHO_ARE_YOU_PATTERNS = re.compile(r"\b(who are you|what are you|your name)\b", re.I)

GREETING_REPLY = "Hi there! I'm Student AI, your campus support assistant. Ask me about admissions, fees, hostel, library, exams, placements, scholarships, and more."
THANKS_REPLY = "You're welcome! Let me know if there's anything else you'd like to know."
BYE_REPLY = "Goodbye! Feel free to come back anytime you have a question."
WHO_ARE_YOU_REPLY = "I'm Student AI, a support chatbot built to help answer common student questions about admissions, fees, hostel, exams, and campus life."

# Similarity threshold: below this we treat it as "no confident match".
# Lowered from the original 0.60, which was rejecting many valid short
# questions because TF-IDF cosine similarity on short strings rarely gets
# that high.
CONFIDENT_THRESHOLD = 0.35
LOW_CONFIDENCE_THRESHOLD = 0.20


def get_response(user_question: str) -> dict:
    if not user_question or not user_question.strip():
        return {
            "answer": "Could you type a question? I'm happy to help with admissions, fees, hostel, exams, and more.",
            "category": None,
            "matched_question": None,
            "score": 0.0,
        }

    raw = user_question.strip()

    if GREETING_PATTERNS.match(raw):
        return {"answer": GREETING_REPLY, "category": "Greeting", "matched_question": None, "score": 1.0}

    if BYE_PATTERNS.match(raw):
        return {"answer": BYE_REPLY, "category": "Farewell", "matched_question": None, "score": 1.0}

    if WHO_ARE_YOU_PATTERNS.search(raw):
        return {"answer": WHO_ARE_YOU_REPLY, "category": "About", "matched_question": None, "score": 1.0}

    if THANKS_PATTERNS.search(raw) and len(raw.split()) <= 4:
        return {"answer": THANKS_REPLY, "category": "Thanks", "matched_question": None, "score": 1.0}

    processed_question = preprocess_text(raw)

    if not processed_question:
        return {
            "answer": "Sorry, I don't have information about that. Could you rephrase your question?",
            "category": None,
            "matched_question": None,
            "score": 0.0,
        }

    user_vector = vectorizer.transform([processed_question])
    similarity = cosine_similarity(user_vector, question_vectors)

    best_match = similarity.argmax()
    best_score = float(similarity[0][best_match])

    if best_score < LOW_CONFIDENCE_THRESHOLD:
        return {
            "answer": "Sorry, I don't have information about that yet. Try asking about admissions, fees, hostel, library, exams, placements, or scholarships.",
            "category": None,
            "matched_question": None,
            "score": best_score,
        }

    answer = df.iloc[best_match]["Answer"]
    category = df.iloc[best_match]["Category"]
    matched_question = df.iloc[best_match]["Question"]

    if best_score < CONFIDENT_THRESHOLD:
        # We have a guess but aren't fully confident -- say so instead of
        # asserting it with full confidence.
        answer = f"I'm not fully sure, but this might help: {answer}"

    return {
        "answer": answer,
        "category": category,
        "matched_question": matched_question,
        "score": best_score,
    }
