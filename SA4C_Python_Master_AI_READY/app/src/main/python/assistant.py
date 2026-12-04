import ast
import json
import re
import sqlite3
from pathlib import Path


def _db(data_dir):
    folder = Path(data_dir) / "sa4c_agent"
    folder.mkdir(parents=True, exist_ok=True)
    db = sqlite3.connect(str(folder / "agent_memory.sqlite3"))
    db.execute(
        "CREATE TABLE IF NOT EXISTS memories "
        "(id INTEGER PRIMARY KEY, prompt TEXT, solution TEXT, created_at TEXT DEFAULT CURRENT_TIMESTAMP)"
    )
    db.execute(
        "CREATE TABLE IF NOT EXISTS skills "
        "(id INTEGER PRIMARY KEY, name TEXT UNIQUE, trigger_text TEXT, content TEXT, "
        "created_at TEXT DEFAULT CURRENT_TIMESTAMP)"
    )
    db.commit()
    return db


def _tokens(text):
    return set(re.findall(r"[a-zA-Z_]+|[\u0980-\u09FF]+", str(text).lower()))


def _syntax(code):
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return (
            f"Syntax error: {exc.msg}\nLine: {exc.lineno}, column: {exc.offset}\n"
            "Indentation, colon, bracket ও quotation mark পরীক্ষা করুন।"
        )
    funcs = sum(isinstance(n, (ast.FunctionDef, ast.AsyncFunctionDef)) for n in ast.walk(tree))
    loops = sum(isinstance(n, (ast.For, ast.While)) for n in ast.walk(tree))
    classes = sum(isinstance(n, ast.ClassDef) for n in ast.walk(tree))
    return (
        f"Syntax: সঠিক | Functions: {funcs} | Loops: {loops} | Classes: {classes}\n"
        "কোড execute করা হয়নি; শুধু AST বিশ্লেষণ করা হয়েছে।"
    )


def _explain(code):
    try:
        tree = ast.parse(code)
    except SyntaxError as exc:
        return "Syntax ঠিক করুন: " + exc.msg
    lines = ["কোডের গঠন:"]
    for node in tree.body:
        if isinstance(node, (ast.FunctionDef, ast.AsyncFunctionDef)):
            lines.append(f"- {node.name}() function")
        elif isinstance(node, ast.ClassDef):
            lines.append(f"- {node.name} class")
        elif isinstance(node, (ast.Import, ast.ImportFrom)):
            lines.append("- Module import")
        elif isinstance(node, ast.Assign):
            lines.append("- Variable assignment")
        elif isinstance(node, ast.For):
            lines.append("- for loop")
        elif isinstance(node, ast.While):
            lines.append("- while loop")
        elif isinstance(node, ast.If):
            lines.append("- if condition")
        else:
            lines.append(f"- {type(node).__name__} statement")
    return "\n".join(lines)


def _built_in_skill(prompt):
    text = prompt.lower()
    if any(word in text for word in ("calculator", "ক্যালকুলেটর", "যোগফল")):
        return (
            'a = float(input("প্রথম সংখ্যা: "))\n'
            'b = float(input("দ্বিতীয় সংখ্যা: "))\n'
            'print("যোগফল =", a + b)'
        )
    if any(word in text for word in ("prime", "মৌলিক")):
        return (
            "def is_prime(n):\n"
            "    if n < 2: return False\n"
            "    for d in range(2, int(n ** 0.5) + 1):\n"
            "        if n % d == 0: return False\n"
            "    return True\n\n"
            "print(is_prime(17))"
        )
    if any(word in text for word in ("fibonacci", "ফিবোনাচ্চি")):
        return (
            "def fibonacci(count):\n"
            "    result = []\n"
            "    a, b = 0, 1\n"
            "    for _ in range(count):\n"
            "        result.append(a)\n"
            "        a, b = b, a + b\n"
            "    return result\n\n"
            "print(fibonacci(10))"
        )
    if any(word in text for word in ("factorial", "ফ্যাক্টোরিয়াল")):
        return (
            "def factorial(n):\n"
            "    if n < 0: raise ValueError('n must be non-negative')\n"
            "    result = 1\n"
            "    for x in range(2, n + 1): result *= x\n"
            "    return result\n\n"
            "print(factorial(5))"
        )
    return None


def _custom_skills(prompt):
    folder = Path(__file__).parent / "custom_skills"
    found = []
    if not folder.exists():
        return found
    text = prompt.lower()
    for file in sorted(folder.glob("*.json")):
        try:
            item = json.loads(file.read_text(encoding="utf-8"))
            triggers = item.get("triggers", [])
            if any(str(trigger).lower() in text for trigger in triggers):
                found.append((len(triggers), item.get("name", file.stem), item.get("response", "")))
        except (OSError, ValueError, TypeError):
            continue
    found.sort(key=lambda item: item[0], reverse=True)
    return found


def _knowledge(prompt):
    folder = Path(__file__).parent / "knowledge" / "inbox"
    snippets = []
    if folder.exists():
        words = [word for word in prompt.split() if len(word) > 3]
        for file in sorted(folder.glob("*.md")) + sorted(folder.glob("*.txt")):
            try:
                content = file.read_text(encoding="utf-8")[:5000]
                if any(word.lower() in content.lower() for word in words):
                    snippets.append((file.name, content))
            except OSError:
                continue
    return snippets[:3]


def _memory_matches(prompt, data_dir):
    db = _db(data_dir)
    try:
        rows = db.execute(
            "SELECT prompt, solution FROM memories ORDER BY id DESC LIMIT 100"
        ).fetchall()
    finally:
        db.close()
    query_tokens = _tokens(prompt)
    scored = []
    for old_prompt, solution in rows:
        old_tokens = _tokens(old_prompt)
        score = len(query_tokens & old_tokens) / max(1, len(query_tokens | old_tokens))
        if score >= 0.25:
            scored.append((score, old_prompt, solution))
    scored.sort(key=lambda item: item[0], reverse=True)
    return scored[:2]


def learn(prompt, previous_answer, correction, data_dir):
    db = _db(data_dir)
    try:
        db.execute(
            "INSERT INTO memories(prompt, solution) VALUES(?, ?)",
            (str(prompt)[:4000], str(correction)[:12000]),
        )
        # Stable name: unlike Python's randomized hash(), this survives app restarts.
        import hashlib
        name = "learned_" + hashlib.sha256(str(prompt).encode("utf-8")).hexdigest()[:16]
        db.execute(
            "INSERT OR REPLACE INTO skills(name, trigger_text, content) VALUES(?, ?, ?)",
            (name, str(prompt)[:180], str(correction)[:12000]),
        )
        db.commit()
        count = db.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
    finally:
        db.close()
    return (
        f"সংশোধন লোকাল Memory-তে সংরক্ষিত হয়েছে।\nমোট শেখা উদাহরণ: {count}\n"
        "এটি model weights train করেনি; persistent memory/skill হিসেবে শিখেছে।"
    )


def respond(prompt, mode=0, data_dir="."):
    prompt = str(prompt).strip()
    if not prompt:
        return "কাজ বা code লিখুন।"

    if mode == 5 or prompt.lower() == "show memory":
        db = _db(data_dir)
        try:
            memories = db.execute("SELECT COUNT(*) FROM memories").fetchone()[0]
            skills = db.execute("SELECT COUNT(*) FROM skills").fetchone()[0]
        finally:
            db.close()
        root = Path(__file__).parent
        custom_dir = root / "custom_skills"
        knowledge_dir = root / "knowledge" / "inbox"
        custom_count = len(list(custom_dir.glob("*.json"))) if custom_dir.exists() else 0
        knowledge_count = (
            len(list(knowledge_dir.glob("*.md"))) + len(list(knowledge_dir.glob("*.txt")))
            if knowledge_dir.exists() else 0
        )
        return (
            f"Persistent memories: {memories}\nLearned skills: {skills}\n"
            f"Custom JSON skills: {custom_count}\nKnowledge files: {knowledge_count}"
        )

    code_like = "\n" in prompt or any(
        token in prompt for token in ("def ", "print(", "import ", "if ", "for ", "while ")
    )
    if mode == 1:
        custom = _custom_skills(prompt)
        if custom:
            return f"Custom Skill: {custom[0][1]}\n\n{custom[0][2]}"
        return _built_in_skill(prompt) or (
            "এই কাজের template নেই। custom_skills ফোল্ডারে JSON skill যোগ করতে পারো।"
        )
    if mode == 2:
        return _explain(prompt) if code_like else "নির্দিষ্ট Python code দিন।"
    if mode == 3:
        return _syntax(prompt) if code_like else "সমস্যার code ও error message দিন।"
    if mode == 4:
        return (
            "Python শেখার ক্রম: variable → condition → loop → list/dict → function "
            "→ file → exception → OOP → testing → project."
        )

    memories = _memory_matches(prompt, data_dir)
    if memories:
        return "আগের শেখা অভিজ্ঞতার সঙ্গে মিল পেয়েছি:\n" + "\n".join(
            f"প্রশ্ন: {question}\nসংরক্ষিত সমাধান: {solution}"
            for _, question, solution in memories
        )

    custom = _custom_skills(prompt)
    if custom:
        return f"Custom Skill: {custom[0][1]}\n\n{custom[0][2]}"

    knowledge = _knowledge(prompt)
    if knowledge:
        return "\n\n".join(f"Knowledge: {name}\n{content}" for name, content in knowledge)

    if code_like:
        return _syntax(prompt) + "\n\n" + _explain(prompt)
    return _built_in_skill(prompt) or (
        "এই প্রশ্নের জন্য local skill নেই। কাজটি input, expected behavior এবং output "
        "সহ নির্দিষ্ট করে লিখুন।"
    )
