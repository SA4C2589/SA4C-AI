import ast
import json
import os
import re
import sqlite3
from pathlib import Path

BASE = Path(__file__).resolve().parent
SKILLS = BASE / "custom_skills"
KNOWLEDGE = BASE / "knowledge" / "inbox"

def _db(data_dir=None):
    # App-private files directory is passed from Android; fallback is for local tests.
    db_path = Path(data_dir) / "sa4c_memory.db" if data_dir else Path.home() / "sa4c_memory.db"
    db_path.parent.mkdir(parents=True, exist_ok=True)
    conn = sqlite3.connect(str(db_path))
    conn.execute("CREATE TABLE IF NOT EXISTS memory (id INTEGER PRIMARY KEY, question TEXT NOT NULL, answer TEXT NOT NULL)")
    return conn

def _tokens(s):
    return set(re.findall(r"[a-zA-Z_][a-zA-Z_0-9]*|[\u0980-\u09FF]+", s.lower()))

def _memory_answer(question, data_dir=None):
    q = _tokens(question)
    if not q:
        return None
    with _db(data_dir) as conn:
        rows = conn.execute("SELECT question, answer FROM memory ORDER BY id DESC LIMIT 500").fetchall()
    best, score = None, 0
    for old_q, answer in rows:
        old = _tokens(old_q)
        overlap = len(q & old) / max(1, len(q | old))
        if overlap > score:
            best, score = answer, overlap
    return best if score >= 0.35 else None

def _skill_answer(question):
    q = question.lower()
    if not SKILLS.exists():
        return None
    for path in sorted(SKILLS.glob("*.json")):
        try:
            data = json.loads(path.read_text(encoding="utf-8"))
            trigger = str(data.get("trigger", "")).lower()
            if trigger and trigger in q:
                return str(data.get("response", ""))
        except Exception:
            continue
    return None

def _knowledge_answer(question):
    if not KNOWLEDGE.exists():
        return None
    q = _tokens(question)
    best, score = None, 0
    for path in list(KNOWLEDGE.glob("*.md")) + list(KNOWLEDGE.glob("*.txt")):
        try:
            content = path.read_text(encoding="utf-8")[:12000]
            overlap = len(q & _tokens(content)) / max(1, len(q))
            if overlap > score:
                best, score = f"জ্ঞানভান্ডার ({path.name}):\n{content}", overlap
        except Exception:
            pass
    return best if score >= 0.25 else None

def _python_check(source):
    try:
        tree = ast.parse(source)
        count = sum(1 for _ in ast.walk(tree))
        return f"Python Syntax: সঠিক\nAST Nodes: {count}\nকোডটি এখানে execute করা হয়নি।"
    except SyntaxError as e:
        return f"Python Syntax Error: {e.msg}\nLine: {e.lineno}, Column: {e.offset}"

def respond(question, mode=0, data_dir=None):
    question = str(question).strip()
    if not question:
        return "প্রশ্ন লিখুন।"
    learned = _memory_answer(question, data_dir)
    if learned:
        return "লোকাল মেমোরি থেকে পাওয়া উত্তর:\n" + learned
    skill = _skill_answer(question)
    if skill:
        return "Custom Skill:\n" + skill
    knowledge = _knowledge_answer(question)
    if knowledge:
        return knowledge
    if mode == 1 or ("def " in question or "import " in question or "print(" in question or "\n" in question):
        return _python_check(question)
    if any(x in question.lower() for x in ("hello", "হ্যালো", "সালাম", "হাই")):
        return "হ্যালো! Python শেখা বা কোড বিশ্লেষণের প্রশ্ন লিখুন।"
    return ("আমি অফলাইন Python সহায়ক। সাধারণ Python syntax, code analysis, "
            "নিজস্ব Skills এবং Knowledge ফাইল ব্যবহার করতে পারি।\n\n"
            "নির্দিষ্ট প্রশ্নের উত্তর শেখাতে নিচের Feedback অংশে সঠিক উত্তর দিয়ে সংরক্ষণ করুন।")

def learn(question, answer, data_dir=None):
    with _db(data_dir) as conn:
        conn.execute("INSERT INTO memory(question, answer) VALUES (?, ?)", (str(question), str(answer)))
    return True
