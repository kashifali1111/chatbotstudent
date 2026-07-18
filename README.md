# 🎓 Student Support Chatbot

A full-stack student support chatbot: a Flask + scikit-learn backend that answers common
student questions (admissions, fees, hostel, library, exams, placements, scholarships, IT
support, and more), paired with a React (Vite) chat UI.

## How it works

- **Backend** (`Backend/`): a Flask API. Incoming messages are cleaned (lowercased,
  punctuation stripped, stopwords removed) and compared against a knowledge base of
  Q&A pairs (`Backend/data/student_support_dataset.csv`) using TF-IDF + cosine
  similarity. It also handles greetings, thanks, and farewells directly, and returns a
  graceful "I don't know" response when nothing matches confidently.
- **Frontend** (`Frontend/`): a React chat UI (sidebar, header, chat window, input box)
  that calls the backend's `/chat` endpoint.

## What was fixed / improved from the original

- `Backend/requirements.txt` was empty — filled in with pinned dependencies.
- The stopword list was computed but never actually applied to user/question text — fixed.
- The similarity threshold (0.60) was too strict for short questions and rejected valid
  matches constantly — tuned to a two-tier threshold (confident vs. best-guess).
- NLTK resource downloads could crash the app on cold start — now guarded and cached.
- `app.py` had a duplicated, broken `if __name__ == "__main__":` block — cleaned up, and
  added input validation, a `/health` endpoint, and error handling.
- The knowledge base only had ~95 entries — expanded to 130+, adding Scholarships,
  Placement, Timetable, Courses, Exams, IT Support, Counseling, Transport, and Sports.
- Greeting/thanks/farewell/"who are you" handling added so the bot feels conversational
  instead of returning "I don't know" to "hi".
- The frontend's API base URL was hardcoded to a specific (possibly dead) Render.com
  deployment — now configurable via `VITE_API_URL` in a `.env` file, defaulting to
  `http://localhost:5000` for local dev.
- Added a typing indicator, a welcome message, auto-scroll to the latest message, and
  disabled input while waiting for a reply.
- Sidebar category links now actually send a relevant quick-question instead of doing
  nothing.
- Removed an empty, unused `message.jsx` file.

## Running it locally

### 1. Backend

```bash
cd Backend
python3 -m venv venv
source venv/bin/activate      # Windows: venv\Scripts\activate
pip install -r requirements.txt
python3 app.py
```

The API will be available at `http://localhost:5000`. Test it:

```bash
curl -X POST http://localhost:5000/chat \
  -H "Content-Type: application/json" \
  -d '{"message": "How can I apply for admission?"}'
```

### 2. Frontend

```bash
cd Frontend
npm install
cp .env.example .env   # adjust VITE_API_URL if your backend isn't on localhost:5000
npm run dev
```

Open the printed local URL (usually `http://localhost:5173`) in your browser.

## Extending the knowledge base

Add more rows to `Backend/data/student_support_dataset.csv` (columns: `ID, Category,
Question, Answer`). More phrasing variety per topic improves matching. Restart the
backend after editing the CSV.

## Deploying

- **Backend**: any Python host (Render, Railway, Fly.io, etc.). Set the `PORT`
  environment variable if required by your host; it's read automatically.
- **Frontend**: `npm run build` produces a static `dist/` folder you can deploy to
  Vercel, Netlify, GitHub Pages, etc. Set `VITE_API_URL` to your deployed backend URL
  before building.
