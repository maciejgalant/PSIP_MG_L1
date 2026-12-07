"""Lokalny trener Python: Tkinter + strumień Ollama. Bez bibliotek z pip."""
from __future__ import annotations

import ast
import json
import queue
import re
import threading
import time
import tkinter as tk
import urllib.error
import urllib.request
from pathlib import Path
from tkinter import filedialog, ttk

API = "http://127.0.0.1:11434"
DEFAULT_MODEL = "qwen2.5-coder:3b"
SYSTEM = (
    "You help a Polish student solve short Python programming exercises. "
    "Follow every explicit constraint, especially for loops and if filtering. "
    "Use Python standard library only. First give one short correct function in a python code block, "
    "When the user asks for a for loop and if, use explicit indented for and if statements. "
    "Do NOT replace them with list comprehensions or a range step that skips the if. "
    "then an example call and expected output, then at most three short Polish explanation sentences. "
    "Never claim you executed code. If 'every second backwards' is ambiguous, state the chosen sequence. "
    "Prefer simple readable code; do not generate files or shell commands."
)


def missing_constraints(answer: str, question: str) -> list[str]:
    """Sprawdza składnię i jawne for/if; nigdy nie wykonuje odpowiedzi modelu."""
    match = re.search(r"```(?:python)?\s*\n(.*?)```", answer, re.S)
    if not match:
        return ["Put the Python function inside a python code block."]
    try:
        tree = ast.parse(match.group(1))
    except SyntaxError as exc:
        return [f"Fix Python syntax: {exc.msg}."]
    explicit = bool(re.search(r"\bfor\b", question, re.I) and re.search(r"\bif\b", question, re.I))
    explicit |= "filtrow" in question.lower() and any(s in question.lower() for s in ("pęt", "petl"))
    missing = []
    if explicit and not any(isinstance(n, ast.For) for n in ast.walk(tree)):
        missing.append("Use an explicit for statement, no list comprehension.")
    if explicit and not any(isinstance(n, ast.If) for n in ast.walk(tree)):
        missing.append("Use an explicit if statement inside the loop to filter. Iterate every integer with step 1 or -1; do not skip filtering with a range step.")
    return missing


class LocalTutor:
    def __init__(self) -> None:
        self.root = tk.Tk()
        self.root.title("Qwen — lokalny trener Pythona")
        self.root.geometry("950x780")
        self.root.minsize(700, 580)
        self.events = queue.Queue()
        self.busy = False
        self.context = ""
        self.model = tk.StringVar(value=DEFAULT_MODEL)
        self.status = tk.StringVar(value="Ollama lokalnie: 127.0.0.1:11434 • kontekst 4096 • odpowiedź do 600 tokenów")
        frame = ttk.Frame(self.root, padding=16)
        frame.pack(fill="both", expand=True)
        ttk.Label(frame, text="Treść zadania", font=("Segoe UI", 14, "bold")).pack(anchor="w")
        self.prompt = tk.Text(frame, height=6, wrap="word", font=("Segoe UI", 11))
        self.prompt.pack(fill="x", pady=(6, 8))
        self.prompt.insert("1.0", "Napisz funkcję co_druga_wspak(), która zwraca liczby od 10 do 1, "
                           "wybierając parzyste: [10, 8, 6, 4, 2]. Użyj pętli for i warunku if.")
        controls = ttk.Frame(frame)
        controls.pack(fill="x")
        ttk.Label(controls, text="Model").pack(side="left")
        ttk.Combobox(controls, textvariable=self.model, width=34,
                     values=[DEFAULT_MODEL, "qwen3:4b-instruct-2507-q4_K_M"]).pack(side="left", padx=6)
        self.ask_button = ttk.Button(controls, text="Rozwiąż", command=self.ask)
        self.ask_button.pack(side="left", padx=4)
        self.warm_button = ttk.Button(controls, text="Rozgrzej model", command=lambda: self.ask(warm=True))
        self.warm_button.pack(side="left", padx=4)
        ttk.Button(controls, text="Dołącz plik .py", command=self.attach).pack(side="left", padx=4)
        ttk.Button(controls, text="Wyczyść kontekst", command=self.clear_context).pack(side="left", padx=4)
        ttk.Label(frame, textvariable=self.status, wraplength=880).pack(fill="x", pady=8)
        holder = ttk.Frame(frame)
        holder.pack(fill="both", expand=True)
        self.output = tk.Text(holder, wrap="word", font=("Consolas", 11), state="disabled")
        scroll = ttk.Scrollbar(holder, command=self.output.yview)
        self.output.configure(yscrollcommand=scroll.set)
        self.output.pack(side="left", fill="both", expand=True)
        scroll.pack(side="right", fill="y")
        ttk.Button(frame, text="Kopiuj odpowiedź", command=self.copy).pack(anchor="e", pady=(8, 0))
        self.root.after(70, self.poll)

    def attach(self) -> None:
        path = filedialog.askopenfilename(filetypes=[("Kod Python", "*.py")])
        if not path:
            return
        try:
            data = Path(path).read_text(encoding="utf-8-sig")
            if len(data) > 8000:
                raise ValueError("Wybierz mniejszy plik (do 8000 znaków), aby odpowiedź pozostała szybka.")
            self.context = f"\n\nContext file {Path(path).name}:\n```python\n{data}\n```"
            self.status.set(f"Dołączono {Path(path).name}, {len(data)} znaków. Plik trafi tylko do lokalnej Ollamy.")
        except (OSError, UnicodeError, ValueError) as exc:
            self.status.set(str(exc))

    def clear_context(self) -> None:
        self.context = ""
        self.status.set("Wyczyszczono dołączony plik. Każde zadanie ma nową rozmowę.")

    def copy(self) -> None:
        self.root.clipboard_clear()
        self.root.clipboard_append(self.output.get("1.0", "end-1c"))

    def ask(self, warm: bool = False) -> None:
        if self.busy:
            return
        prompt = self.prompt.get("1.0", "end-1c").strip()
        if not prompt and not warm:
            self.status.set("Wpisz treść zadania.")
            return
        # Wartości Tk odczytujemy tutaj, zanim uruchomimy wątek sieciowy.
        model = self.model.get().strip()
        payload = {"model": model, "messages": [{"role": "system", "content": SYSTEM},
                   {"role": "user", "content": "Say OK." if warm else prompt + self.context}],
                   "stream": True, "keep_alive": "30m",
                   "options": {"num_ctx": 4096, "num_predict": 8 if warm else 600, "temperature": 0.1}}
        self.busy = True
        self.ask_button.state(["disabled"])
        self.warm_button.state(["disabled"])
        self.output.configure(state="normal")
        self.output.delete("1.0", "end")
        self.output.configure(state="disabled")
        self.status.set("Ładowanie / generowanie… Pierwsze uruchomienie może być dłuższe.")

        def worker() -> None:
            start = time.perf_counter()
            first = None
            try:
                for attempt in range(2):
                    answer = ""
                    request = urllib.request.Request(API + "/api/chat", json.dumps(payload).encode(),
                                                     {"Content-Type": "application/json"})
                    with urllib.request.urlopen(request, timeout=180) as response:
                        for line in response:
                            item = json.loads(line)
                            if item.get("error"):
                                raise RuntimeError(item["error"])
                            token = item.get("message", {}).get("content", "")
                            if token:
                                if first is None:
                                    first = time.perf_counter() - start
                                answer += token
                                self.events.put(("text", token))
                    missing = [] if warm else missing_constraints(answer, prompt)
                    if not missing or attempt == 1:
                        break
                    payload["messages"] += [{"role": "assistant", "content": answer},
                                             {"role": "user", "content": "Rewrite the function. " + " ".join(missing)}]
                    self.events.put(("clear", ""))
                    self.events.put(("status", "Poprawiam składnię lub wymagane for/if…"))
                elapsed = time.perf_counter() - start
                rate = item.get("eval_count", 0) / max(item.get("eval_duration", 1) / 1e9, 0.001)
                note = "UWAGA: niespełnione wymagania for/if lub składnia" if missing else "sprawdź wynik przykładu przed użyciem"
                self.events.put(("status", f"{model} • pierwszy tekst: {first or elapsed:.1f} s • "
                                 f"całość: {elapsed:.1f} s • {rate:.1f} tokenów/s • {note}"))
            except Exception as exc:
                self.events.put(("status", f"Błąd: {exc}. Uruchom Ollama i pobierz model: ollama pull {model}"))
            finally:
                self.events.put(("done", ""))

        threading.Thread(target=worker, daemon=True).start()

    def poll(self) -> None:
        try:
            while True:
                kind, value = self.events.get_nowait()
                if kind == "text":
                    self.output.configure(state="normal")
                    self.output.insert("end", value)
                    self.output.see("end")
                    self.output.configure(state="disabled")
                elif kind == "status":
                    self.status.set(value)
                elif kind == "clear":
                    self.output.configure(state="normal")
                    self.output.delete("1.0", "end")
                    self.output.configure(state="disabled")
                else:
                    self.busy = False
                    self.ask_button.state(["!disabled"])
                    self.warm_button.state(["!disabled"])
        except queue.Empty:
            pass
        self.root.after(70, self.poll)

    def run(self) -> None:
        self.root.mainloop()


if __name__ == "__main__":
    LocalTutor().run()
