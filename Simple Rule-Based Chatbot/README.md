# PyBot – Simple Rule-Based Chatbot

A terminal chatbot built with Python and regular expressions. No external libraries needed.

## How it works
1. **Clean the input:** lowercase, remove apostrophes and punctuation, collapse whitespace.
2. **Context rules:** handle a pending yes/no follow-up (e.g. "want a joke?"), capture the user's name ("my name is ..."), and evaluate simple maths ("12 * 7").
3. **Intent rules:** each intent has keyword regex patterns and a list of response templates. The first intent whose pattern matches wins, and a random template is chosen (if-then logic).
4. **Fallback:** if nothing matches, the bot asks the user to rephrase, and after 3 misses in a row it points to `help`.

Conversation memory (`ctx`) stores the user's name, a pending follow-up and the failure count, so replies stay coherent across turns.

## Run
```bash
python chatbot.py
```

## Example
```
PyBot: Hi! I'm PyBot, a rule-based chatbot. Type 'help' for options or 'bye' to quit.
You: Hello!
PyBot: Hi friend! How can I help?
You: my name is Hrithi
PyBot: Nice to meet you, Hrithi!
You: im sad
PyBot: Sorry to hear that, Hrithi. Want to hear a joke to cheer up?
You: yes
PyBot: Why do programmers prefer dark mode? Because light attracts bugs!
You: what is A* search?
PyBot: A* picks the node with the lowest f(n) = g(n) + h(n): cost so far plus a heuristic estimate to the goal.
You: bye
PyBot: Goodbye Hrithi! Keep learning!
```

## Supported intents
greetings, how are you, feelings, name memory, time, date, jokes, calculator, AI / ML / BFS / DFS / A* / minimax explanations, help, thanks, goodbye.

## Add your own rule
Append a tuple to `INTENTS` in `chatbot.py`:
```python
("coffee", [r"\bcoffee\b", r"\btea\b"], ["I run on electricity, but I hear coffee works for humans!"])
```

## Web version
`chatbot-demo.html` is the same rule engine ported to JavaScript with a chat UI. Open it directly in a browser.
