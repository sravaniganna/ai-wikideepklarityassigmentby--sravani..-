from fastapi import FastAPI, HTTPException
from pydantic import BaseModel
import sqlite3, os, json
import requests
from bs4 import BeautifulSoup

app = FastAPI(title="AI Wiki Quiz Generator")

DB_PATH = os.path.join(os.path.dirname(__file__), "quizzes.db")

def init_db():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    c.execute('''
    CREATE TABLE IF NOT EXISTS quizzes (
        id INTEGER PRIMARY KEY AUTOINCREMENT,
        url TEXT UNIQUE,
        title TEXT,
        payload TEXT
    )
    ''')
    conn.commit()
    conn.close()

init_db()

class GenerateRequest(BaseModel):
    url: str

@app.post("/generate")
def generate(req: GenerateRequest):
    url = req.url.strip()
    if not url.startswith("http"):
        raise HTTPException(status_code=400, detail="Invalid URL")
    # Scrape page
    try:
        resp = requests.get(url, timeout=10)
        resp.raise_for_status()
    except Exception as e:
        raise HTTPException(status_code=400, detail=f"Failed to fetch URL: {e}")
    soup = BeautifulSoup(resp.text, "html.parser")
    # Get title and main content (simple heuristic)
    title = soup.find("h1", {"id": "firstHeading"})
    title_text = title.get_text(strip=True) if title else ""
    content_div = soup.find("div", {"class": "mw-parser-output"})
    paragraphs = []
    sections = []
    if content_div:
        for node in content_div.children:
            if node.name == "p":
                text = node.get_text(strip=True)
                if text:
                    paragraphs.append(text)
            if node.name and node.name.startswith("h"):
                h_text = node.get_text(strip=True)
                if h_text:
                    sections.append(h_text)
    article_text = "\n\n".join(paragraphs[:30])  # limit size for prototype

    # Generate quiz from article text (stubbed)
    generated = generate_quiz_from_text(title_text or url, article_text)

    # Store in sqlite
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    payload_json = json.dumps(generated, ensure_ascii=False)
    try:
        c.execute("INSERT OR REPLACE INTO quizzes (url, title, payload) VALUES (?, ?, ?)",
                  (url, title_text, payload_json))
        conn.commit()
        quiz_id = c.execute("SELECT id FROM quizzes WHERE url = ?", (url,)).fetchone()[0]
    finally:
        conn.close()

    return {"id": quiz_id, "url": url, "title": title_text, "data": generated}

@app.get("/history")
def history():
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    rows = c.execute("SELECT id, url, title FROM quizzes ORDER BY id DESC").fetchall()
    conn.close()
    return [{"id": r[0], "url": r[1], "title": r[2]} for r in rows]

@app.get("/quiz/{quiz_id}")
def get_quiz(quiz_id: int):
    conn = sqlite3.connect(DB_PATH)
    c = conn.cursor()
    row = c.execute("SELECT id, url, title, payload FROM quizzes WHERE id = ?", (quiz_id,)).fetchone()
    conn.close()
    if not row:
        raise HTTPException(status_code=404, detail="Not found")
    return {"id": row[0], "url": row[1], "title": row[2], "data": json.loads(row[3])}

# ------------------------
# Stubbed LLM function
# Replace this with LangChain + real LLM call.
# ------------------------
def generate_quiz_from_text(title, text):
    # VERY simple heuristic generator that picks facts from first paragraphs
    summary = text[:500] + ("..." if len(text) > 500 else "")
    quiz = []
    # create 5 simple placeholder questions
    for i in range(5):
        q = {
            "question": f"Sample question {i+1} about {title}",
            "options": ["Option A", "Option B", "Option C", "Option D"],
            "answer": "Option B",
            "difficulty": ["easy","medium","hard"][i%3],
            "explanation": "This is a placeholder explanation grounded in the article content."
        }
        quiz.append(q)
    generated = {
        "title": title,
        "summary": summary,
        "key_entities": {"people": [], "organizations": [], "locations": []},
        "sections": text.split("\n\n")[:5],
        "quiz": quiz,
        "related_topics": []
    }
    return generated
