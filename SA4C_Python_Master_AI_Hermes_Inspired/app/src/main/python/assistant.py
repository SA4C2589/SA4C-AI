import ast
import json
import os
import re
import sqlite3
from pathlib import Path

def _db(data_dir):
    folder = Path(data_dir) / "sa4c_agent"
    folder.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(folder / "agent_memory.sqlite3"))
    db.execute("CREATE TABLE IF NOT EXISTS memories (id INTEGER PRIMARY KEY, prompt TEXT, solution TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
    db.execute("CREATE TABLE IF NOT EXISTS skills (id INTEGER PRIMARY KEY, name TEXT UNIQUE, trigger_text TEXT, content TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)")
    db.commit()
    return db

def _syntax(code):
    try:
        tree = ast.parse(code)
    except SyntaxError as e:
        return f"Syntax error: {e.msg}\nLine: {e.lineno}, column: {e.offset}\nIndentation, colon, bracket ও quotation mark পরীক্ষা করুন।"
    funcs = sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n in ast.walk(tree))
    loops = sum(isinstance(n, (ast.For, ast.While)) for n in ast.walk(tree))
    classes = sum(isinstance(n, ast.ClassDef) for n in ast.walk(tree))
    return f"Syntax: সঠিক | Functions: {funcs} | Loops: {loops} | Classes: {classes}\nকোড execute করা হয়নি; শুধু AST বিশ্লেষণ করা হয়েছে।"

def _explain(code):
    try: tree = ast.parse(code)
    except SyntaxError as e: return "Syntax ঠিক করুন: " + e.msg
    lines = ["কোডের গঠন:"]
    for n in tree.body:
        if isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)): lines.append(f"- {n.name}() function")
        elif isinstance(n, ast.ClassDef): lines.append(f"- {n.name} class")
        elif isinstance(n, (ast.Import, ast.ImportFrom)): lines.append("- Module import")
        elif isinstance(n, ast.Assign): lines.append("- Variable assignment")
        elif isinstance(n, ast.For): lines.append("- for loop")
        elif isinstance(n, ast.While): lines.append("- while loop")
        elif isinstance(n, ast.If): lines.append("- if condition")
        else: lines.append(f"- {type(n).__name__} statement")
    return "\n".join(lines)

def _built_in_skill(prompt):
    p = prompt.lower()
    if any(x in p for x in ("calculator", "ক্যালকুলেটর", "যোগফল")):
        return 'a = float(input("প্রথম সংখ্যা: "))\nb = float(input("দ্বিতীয় সংখ্যা: "))\nprint("যোগফল =", a + b)'
    if any(x in p for x in ("prime", "মৌলিক")):
        return 'def is_prime(n):\n    if n < 2: return False\n    for d in range(2, int(n ** 0.5) + 1):\n        if n % d == 0: return False\n    return True\n\nprint(is_prime(17))'
    if any(x in p for x in ("fibonacci", "ফিবোনাচ্চি")):
        return 'def fibonacci(count):\n    result=[]\n    a,b=0,1\n    for _ in range(count):\n        result.append(a)\n        a,b=b,a+b\n    return result\n\nprint(fibonacci(10))'
    if any(x in p for x in ("factorial", "ফ্যাক্টোরিয়াল")):
        return 'def factorial(n):\n    if n < 0: raise ValueError("n must be non-negative")\n    result=1\n    for x in range(2,n+1): result*=x\n    return result\n\nprint(factorial(5))'
    return None

def _custom_skills(prompt):
    folder = Path(__file__).parent / "custom_skills"
    found = []
    if not folder.exists(): return found
    terms = set(re.findall(r"[a-zA-Z_]+|[\u0980-\u09FF]+", prompt.lower()))
    for file in folder.glob("*.json"):
        try:
            item = json.loads(file.read_text(encoding="utf-8"))
            triggers = item.get("triggers", [])
            if any(str(t).lower() in prompt.lower() for t in triggers):
                found.append((len(triggers), item.get("name", file.stem), item.get("response", "")))
        except Exception:
            continue
    found.sort(reverse=True)
    return found

def _knowledge(prompt):
    folder = Path(__file__).parent / "knowledge" / "inbox"
    snippets = []
    if folder.exists():
        for file in sorted(folder.glob("*.md")) + sorted(folder.glob("*.txt")):
            try:
                content = file.read_text(encoding="utf-8")[:5000]
                if any(word.lower() in content.lower() for word in prompt.split() if len(word) > 3):
                    snippets.append((file.name, content))
            except Exception:
                pass
    return snippets[:3]

def _memory_matches(prompt, data_dir):
    db = _db(data_dir)
    rows = db.execute("SELECT prompt, solution FROM memories ORDER BY id DESC LIMIT 100").fetchall()
    db.close()
    q = set(re.findall(r"[a-zA-Z_]+|[\u0980-\u09FF]+", prompt.lower()))
    scored = []
    for old_prompt, solution in rows:
        words = set(re.findall(r"[a-zA-Z_]+|[\u0980-\u09FF]+", old_prompt.lower()))
        score = len(q & words) / max(1, len(q | words))
        if score >= 0.25: scored.append((score, old_prompt, solution))
    scored.sort(reverse=True)
    return scored[:2]

def learn(prompt, previous_answer, correction, data_dir):
    db = _db(data_dir)
    db.execute("INSERT INTO memories(prompt, solution) VALUES(?, ?)", (prompt[:4000], correction[:12000]))
    # Save a reusable procedural skill when user supplies a clear rule/example.
    name = "learned_" + str(abs(hash(prompt)) % 100000000)
    trigger = prompt[:180]
    db.execute("INSERT OR REPLACE INTO skills(name, trigger_text, content) VALUES(?, ?, ?)",
               (name, trigger, correction[:12000]))
    db.commit()
    count = db.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
    db.close()
    return f"সংশোধন লোকাল Memory-তে সংরক্ষিত হয়েছে।\nমোট শেখা উদাহরণ: {count}\nপরেরবার কাছাকাছি কাজ এলে এই অভিজ্ঞতা মনে করিয়ে দেওয়া হবে। এটি model weights train করেনি; persistent memory/skill হিসেবে শিখেছে।"

def respond(prompt, mode=0, data_dir="."):
    prompt = str(prompt).strip()
    if not prompt: return "কাজ বা code লিখুন।"
    if mode == 5 or prompt.lower() == "show memory":
        db = _db(data_dir)
        m = db.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
        s = db.execute("SELECT COUNT(*) FROM skills").fetchone()[0]
        db.close()
        custom = len(list((Path(__file__).parent / "custom_skills").glob("*.json")))
        docs = len(list((Path(__file__).parent / "knowledge" / "inbox").glob("*")))
        return f"Persistent memories: {m}\nLearned skills: {s}\nCustom JSON skills: {custom}\nKnowledge files: {docs}"
    if mode == 1:
        custom = _custom_skills(prompt)
        if custom: return f"Custom Skill: {custom[0][1]}\n\n{custom[0][2]}"
        return _built_in_skill(prompt) or "এই কাজের template নেই। custom_skills ফোল্ডারে JSON skill যোগ করতে পারো।"
    code_like = "\n" in prompt or any(x in prompt for x in ("def ", "print(", "import ", "if ", "for ", "while "))
    if mode == 2: return _explain(prompt) if code_like else "নির্দিষ্ট topic দিন: function, loop, list ইত্যাদি।"
    if mode == 3: return _syntax(prompt) if code_like else "সমস্যার code ও error message দিন।"
    if mode == 4:
        return "Python শেখার ক্রম: variable → condition → loop → list/dict → function → file → exception → OOP → testing → project."
    memories = _memory_matches(prompt, data_dir)
    if memories:
        return "আগের শেখা অভিজ্ঞতার সঙ্গে মিল পেয়েছি:\n" + "\n".join(f"প্রশ্ন: {q}\nসংরক্ষিত সমাধান: {a}" for _, q, a in memories)
    custom = _custom_skills(prompt)
    if custom: return f"Custom Skill: {custom[0][1]}\n\n{custom[0][2]}"
    knowledge = _knowledge(prompt)
    if knowledge: return "\n\n".join(f"Knowledge: {name}\n{body}" for name, body in knowledge)
    if code_like: return _syntax(prompt) + "\n\n" + _explain(prompt)
    return _built_in_skill(prompt) or "এই প্রশ্নের জন্য local skill নেই। কাজটি input, expected behavior এবং output সহ নির্দিষ্ট করে লিখুন।"
