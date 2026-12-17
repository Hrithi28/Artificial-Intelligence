"""
PyBot - a simple rule-based chatbot.

Pipeline for every message:
  1. clean()        -> lowercase, strip punctuation, collapse spaces
  2. context rules  -> pending yes/no follow-ups, name capture, calculator
  3. intent rules   -> regex keyword patterns mapped to response templates (if-then)
  4. fallback       -> graceful reply when nothing matches

Conversation memory (`ctx`) keeps the user's name, a pending follow-up
question and how many times in a row the bot failed to understand.
"""

import random
import re
from datetime import datetime

BOT = "PyBot"

# ---------------------------------------------------------------- text cleaning
def clean(text: str) -> str:
    text = text.lower().replace("'", "")          # what's -> whats, i'm -> im
    text = re.sub(r"[^a-z0-9\s]", " ", text)      # drop punctuation / symbols
    return re.sub(r"\s+", " ", text).strip()      # collapse whitespace


# ------------------------------------------------------------------ intent rules
# (intent, [regex patterns on cleaned text], [response templates])
# Order matters: the first intent whose pattern matches wins.
INTENTS = [
    ("bye", [r"\b(bye|goodbye|exit|quit|see you|cya|good night)\b"],
     ["Goodbye {name}! Keep learning!", "See you later, {name}!", "Bye {name}, have a great day!"]),

    ("thanks", [r"\b(thanks|thank you|thx|ty)\b"],
     ["You're welcome, {name}!", "Happy to help!", "Anytime!"]),

    ("how_are_you", [r"\bhow (are|r) (you|u)\b", r"\bhows it going\b", r"\bwhats up\b", r"\bsup\b"],
     ["I'm just code, but I'm running great! How about you?",
      "Doing well, thanks for asking! How are you?"]),

    ("feel_good", [r"\b(im|i am|feeling) (good|fine|great|happy|awesome|okay|ok|excited)\b"],
     ["Glad to hear that, {name}!", "Awesome! Let's keep the good mood going."]),

    ("feel_bad", [r"\b(im|i am|feeling) (sad|tired|bored|stressed|upset|sick|angry)\b"],
     ["Sorry to hear that, {name}. Want to hear a joke to cheer up?"]),

    ("greeting", [r"\b(hi|hello|hey|hola|namaste|vanakkam)\b", r"\bgood (morning|afternoon|evening)\b"],
     ["Hello {name}! I'm " + BOT + ". Type 'help' to see what I can do.",
      "Hey {name}! Nice to see you.", "Hi {name}! How can I help?"]),

    ("name_ask", [r"\b(whats|what is) your name\b", r"\bwho are you\b"],
     ["I'm " + BOT + ", a rule-based chatbot built with Python and regular expressions."]),

    ("my_name", [r"\b(whats|what is) my name\b", r"\bdo you know my name\b"],
     ["__MYNAME__"]),

    ("how_work", [r"\bhow do you work\b", r"\bhow were you (built|made)\b", r"\bwhat are you\b"],
     ["I clean your text, match it against keyword patterns (regex), and pick a reply from "
      "if-then rules. No machine learning involved!"]),

    ("time", [r"\b(what )?time\b"],
     ["It's {time} right now."]),

    ("date", [r"\b(todays )?(date|day)\b", r"\bwhat day is it\b"],
     ["Today is {date}."]),

    ("joke", [r"\bjoke\b", r"\bmake me laugh\b", r"\bfunny\b"],
     ["Why do programmers prefer dark mode? Because light attracts bugs!",
      "There are 10 kinds of people: those who understand binary and those who don't.",
      "A SQL query walks into a bar, sees two tables and asks: 'Can I join you?'"]),

    ("what_ai", [r"\bwhat is (ai|artificial intelligence)\b", r"\bartificial intelligence\b"],
     ["AI is the field of building machines that perform tasks needing human-like intelligence: "
      "searching, planning, learning and reasoning."]),

    ("what_ml", [r"\bmachine learning\b", r"\bwhat is ml\b"],
     ["Machine learning lets programs learn patterns from data instead of following hand-written rules. "
      "(I'm the opposite: every reply of mine is a hand-written rule!)"]),

    ("bfs", [r"\b(bfs|breadth first)\b"],
     ["BFS explores a graph level by level using a queue. It finds the shortest path when all steps cost the same."]),

    ("dfs", [r"\b(dfs|depth first)\b"],
     ["DFS goes as deep as possible along a branch before backtracking, using a stack or recursion."]),

    ("astar", [r"\ba star\b", r"\ba search\b"],
     ["A* picks the node with the lowest f(n) = g(n) + h(n): cost so far plus a heuristic estimate to the goal."]),

    ("minimax", [r"\bminimax\b"],
     ["Minimax is a game-tree algorithm: one player maximises the score, the other minimises it, "
      "and each assumes the opponent plays optimally."]),

    ("help", [r"\b(help|what can you do|options|menu)\b"],
     ["I can: greet you, remember your name ('my name is ...'), tell the time/date, tell jokes, "
      "do maths ('12 * 7'), and explain AI, ML, BFS, DFS, A* and minimax. Type 'bye' to exit."]),
]

NAME_STOPWORDS = {"good", "fine", "great", "happy", "okay", "ok", "sad", "tired", "bored", "stressed",
                  "upset", "sick", "angry", "awesome", "excited", "here", "back", "ready", "not", "so", "very"}
FALLBACKS = ["Hmm, I didn't understand that. Try asking about AI, BFS, the time, or say 'help'.",
             "I'm not sure how to respond to that. Type 'help' to see what I know.",
             "Sorry, that's outside my rules. Could you rephrase?"]


# ---------------------------------------------------------------------- helpers
def fill(template: str, ctx: dict) -> str:
    now = datetime.now()
    return (template.replace("{name}", ctx["name"] or "friend")
                    .replace("{time}", now.strftime("%I:%M %p"))
                    .replace("{date}", now.strftime("%A, %d %B %Y")))


def calculate(raw: str):
    m = re.search(r"(-?\d+(?:\.\d+)?)\s*([+\-*/x])\s*(-?\d+(?:\.\d+)?)", raw.lower())
    if not m:
        return None
    a, op, b = float(m.group(1)), m.group(2), float(m.group(3))
    if op == "+": r = a + b
    elif op == "-": r = a - b
    elif op in "*x": r = a * b
    else:
        if b == 0:
            return "I can't divide by zero!"
        r = a / b
    return f"{m.group(1)} {op} {m.group(3)} = {int(r) if r == int(r) else round(r, 4)}"


def get_reply(raw: str, ctx: dict) -> str:
    text = clean(raw)
    if not text:
        return "Say something and I'll reply!"

    # 1. pending yes/no follow-up (conversation flow)
    if ctx["awaiting"] == "joke":
        ctx["awaiting"] = None
        if re.search(r"\b(yes|yeah|yep|sure|ok|okay|please)\b", text):
            return fill(random.choice(next(r for n, _, r in INTENTS if n == "joke")), ctx)
        if re.search(r"\b(no|nope|nah)\b", text):
            return "No problem. I'm here if you need anything."

    # 2. name capture ("my name is X", "I am X", "call me X")
    m = re.search(r"\b(?:my name is|i am|im|call me)\s+([a-z]+)\b", text)
    if m and m.group(1) not in NAME_STOPWORDS:
        ctx["name"] = m.group(1).capitalize()
        return f"Nice to meet you, {ctx['name']}!"

    # 3. calculator rule (needs raw text for operators)
    calc = calculate(raw)
    if calc:
        return calc

    # 4. intent rules
    for intent, patterns, responses in INTENTS:
        if any(re.search(p, text) for p in patterns):
            ctx["fails"] = 0
            ctx["last"] = intent
            if intent == "my_name":
                return f"Your name is {ctx['name']}." if ctx["name"] else \
                       "I don't know yet. Tell me: 'my name is ...'"
            if intent == "feel_bad":
                ctx["awaiting"] = "joke"
            return fill(random.choice(responses), ctx)

    # 5. fallback
    ctx["fails"] += 1
    if ctx["fails"] >= 3:
        ctx["fails"] = 0
        return "I keep missing your point. Type 'help' to see exactly what I understand."
    return random.choice(FALLBACKS)


def main():
    ctx = {"name": None, "awaiting": None, "last": None, "fails": 0}
    print(f"{BOT}: Hi! I'm {BOT}, a rule-based chatbot. Type 'help' for options or 'bye' to quit.")
    while True:
        try:
            raw = input("You: ")
        except (EOFError, KeyboardInterrupt):
            print(f"\n{BOT}: Goodbye!")
            break
        reply = get_reply(raw, ctx)
        print(f"{BOT}: {reply}")
        if ctx["last"] == "bye":
            break


if __name__ == "__main__":
    main()
