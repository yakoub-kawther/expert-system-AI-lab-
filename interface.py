import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from base.rules import Rule
from chaining.forwrd import forward_chaining, manage_conflict

# ── colours ────────────────────────────────────────────────────────────────────
BG       = "#0f1117"
PANEL    = "#1a1d27"
CARD     = "#21253a"
ACCENT   = "#4f8ef7"
ACCENT2  = "#7c3aed"
SUCCESS  = "#22c55e"
WARNING  = "#f59e0b"
DANGER   = "#ef4444"
TEXT     = "#e2e8f0"
TEXT_DIM = "#64748b"
BORDER   = "#2d3148"
WHITE    = "#ffffff"

# ── fonts — Segoe UI throughout ───────────────────────────────────────────────
FT  = ("Segoe UI", 20, "bold")   # title
FH  = ("Segoe UI", 11, "bold")   # section headers & buttons
FB  = ("Segoe UI", 10)           # body / radio
FS  = ("Segoe UI",  9)           # small labels
FM  = ("Segoe UI", 10)           # entries
FTR = ("Segoe UI", 10)           # trace

# ── icons ──────────────────────────────────────────────────────────────────────
OK   = "✔"
FAIL = "✘"


# ── helpers ────────────────────────────────────────────────────────────────────
def btn(parent, text, cmd, color=ACCENT, width=14):
    b = tk.Button(parent, text=text, command=cmd,
                  bg=color, fg=WHITE, font=FH,
                  relief="flat", cursor="hand2", width=width,
                  activebackground=color, activeforeground=WHITE,
                  pady=5, padx=8)
    b.bind("<Enter>", lambda e: b.config(bg=_hl(color)))
    b.bind("<Leave>", lambda e: b.config(bg=color))
    return b

def _hl(c):
    return "#{:02x}{:02x}{:02x}".format(
        min(255, int(c[1:3], 16) + 30),
        min(255, int(c[3:5], 16) + 30),
        min(255, int(c[5:7], 16) + 30))

def section(parent, title):
    outer = tk.Frame(parent, bg=BG)
    outer.pack(fill="x", padx=6, pady=(0, 8))
    tk.Label(outer, text=title, font=FH, bg=BG, fg=TEXT).pack(anchor="w", pady=(0, 3))
    inner = tk.Frame(outer, bg=CARD,
                     highlightthickness=1, highlightbackground=BORDER)
    inner.pack(fill="x")
    return inner


# ══════════════════════════════════════════════════════════════════════════════
#  BACKWARD CHAINING PLACEHOLDER
# ══════════════════════════════════════════════════════════════════════════════
def backward_chaining(rules, facts, goal, log, _visited=None):
    if _visited is None:
        _visited = set()
        log("═" * 52)
        log(f"  BACKWARD CHAINING  —  Goal: {goal}")
        log("═" * 52)
        log(f"  Initial facts : {facts}\n")

    if goal in facts:
        log(f"  {OK} '{goal}' already in facts.")
        return True
    if goal in _visited:
        log(f"  {FAIL} '{goal}' already attempted (cycle).")
        return False
    _visited.add(goal)

    candidates = sorted(
        [r for r in rules if r.conclusion == goal],
        key=lambda r: (-r.specificity, r.index))

    for rule in candidates:
        log(f"  Trying  {rule}")
        ok = True
        for p in rule.premises:
            log(f"    Sub-goal: '{p}'")
            if not backward_chaining(rules, facts, p, log, _visited):
                ok = False
                log(f"    {FAIL} '{p}' failed  →  backtrack")
                break
        if ok:
            if rule.conclusion not in facts:
                facts.append(rule.conclusion)
            log(f"  {OK} Proved '{rule.conclusion}' via {rule.name}")
            return True

    log(f"  {FAIL} Cannot prove '{goal}'.")
    return False


# ══════════════════════════════════════════════════════════════════════════════
#  FORWARD CHAINING WRAPPER  (captures print → log)
# ══════════════════════════════════════════════════════════════════════════════
def forward_logged(rules, facts, goal, log):
    import io
    buf = io.StringIO()
    old = sys.stdout
    sys.stdout = buf
    result = forward_chaining(rules, facts, goal)
    sys.stdout = old
    for line in buf.getvalue().splitlines():
        log(line)
    return result, (goal in result)


# ══════════════════════════════════════════════════════════════════════════════
#  APP
# ══════════════════════════════════════════════════════════════════════════════
class App:
    def __init__(self, root):
        self.root  = root
        self.rules = []

        root.title("Expert System Shell — Order 0")
        root.configure(bg=BG)
        root.geometry("1150x700")
        root.minsize(900, 580)

        self._topbar()
        self._body()

    # ── TOP BAR ────────────────────────────────────────────────────────────────
    def _topbar(self):
        bar = tk.Frame(self.root, bg=PANEL, height=54)
        bar.pack(fill="x")
        bar.pack_propagate(False)
        tk.Label(bar, text="⚙  EXPERT SYSTEM SHELL",
                 font=FT, bg=PANEL, fg=ACCENT).pack(side="left", padx=18, pady=8)
        tk.Label(bar, text="Order 0  |  Propositional Logic",
                 font=FS, bg=PANEL, fg=TEXT_DIM).pack(side="left", pady=16)

    # ── BODY ───────────────────────────────────────────────────────────────────
    def _body(self):
        body = tk.Frame(self.root, bg=BG)
        body.pack(fill="both", expand=True)

        body.columnconfigure(0, weight=4, minsize=360)
        body.columnconfigure(1, weight=6, minsize=420)
        body.rowconfigure(0, weight=1)

        left  = tk.Frame(body, bg=BG)
        right = tk.Frame(body, bg=BG)
        left .grid(row=0, column=0, sticky="nsew", padx=(8, 4), pady=8)
        right.grid(row=0, column=1, sticky="nsew", padx=(4, 8), pady=8)

        self._left(left)
        self._right(right)

    # ── LEFT ───────────────────────────────────────────────────────────────────
    def _left(self, p):

        # 1 · Upload Rules File
        s1 = section(p, "1 · Upload Rules File")
        r1 = tk.Frame(s1, bg=CARD); r1.pack(fill="x", padx=10, pady=8)
        self.lbl_rules = tk.Label(r1, text="No file selected",
                                   font=FS, bg=CARD, fg=TEXT_DIM, anchor="w", width=28)
        self.lbl_rules.pack(side="left")
        btn(r1, "⬆  Browse", self._load_rules, width=9).pack(side="left", padx=(6, 0))

        # 2 · Upload Facts File
        s2 = section(p, "2 · Upload Facts File")
        r2 = tk.Frame(s2, bg=CARD); r2.pack(fill="x", padx=10, pady=(8, 4))
        self.lbl_facts = tk.Label(r2, text="No file selected",
                                   font=FS, bg=CARD, fg=TEXT_DIM, anchor="w", width=28)
        self.lbl_facts.pack(side="left")
        btn(r2, "⬆  Browse", self._load_facts, width=9).pack(side="left", padx=(6, 0))

        tk.Label(s2, text="— or type manually (comma-separated) —",
                 font=FS, bg=CARD, fg=TEXT_DIM).pack(padx=10, anchor="w")
        self.facts_var = tk.StringVar()
        tk.Entry(s2, textvariable=self.facts_var, bg=PANEL, fg=TEXT, font=FM,
                 insertbackground=ACCENT, relief="flat",
                 highlightthickness=1, highlightcolor=ACCENT,
                 highlightbackground=BORDER).pack(fill="x", padx=10, pady=(4, 10))

        # 3 · Choose a Chaining
        s3 = section(p, "3 · Choose a Chaining")
        r3 = tk.Frame(s3, bg=CARD); r3.pack(padx=10, pady=8, anchor="w")
        self.chain = tk.StringVar(value="forward")
        tk.Radiobutton(r3, text="Forward", variable=self.chain, value="forward",
                       bg=CARD, fg=TEXT, selectcolor=ACCENT2,
                       activebackground=CARD, font=FB).pack(side="left", padx=(0, 20))
        tk.Radiobutton(r3, text="Backward  (coming soon)", variable=self.chain, value="backward",
                       bg=CARD, fg=TEXT_DIM, selectcolor=ACCENT2,
                       activebackground=CARD, font=FB).pack(side="left")

        # 4 · Goal
        s4 = section(p, "4 · Goal to Prove")
        self.goal_var = tk.StringVar()
        tk.Entry(s4, textvariable=self.goal_var, bg=PANEL, fg=TEXT, font=FM,
                 insertbackground=ACCENT, relief="flat",
                 highlightthickness=1, highlightcolor=ACCENT,
                 highlightbackground=BORDER).pack(fill="x", padx=10, pady=8)

        # RUN / CLEAR
        br = tk.Frame(p, bg=BG); br.pack(fill="x", padx=6, pady=(6, 0))
        btn(br, "▶  RUN",   self._run,   color=SUCCESS, width=12).pack(side="left")
        btn(br, "✖  CLEAR", self._clear, color=DANGER,  width=9).pack(side="left", padx=(8, 0))

    # ── RIGHT ──────────────────────────────────────────────────────────────────
    def _right(self, p):
        # Knowledge Base
        kb_outer = tk.Frame(p, bg=BG); kb_outer.pack(fill="x", padx=6, pady=(0, 8))
        tk.Label(kb_outer, text="Knowledge Base", font=FH, bg=BG, fg=TEXT).pack(anchor="w", pady=(0, 3))
        kb_card = tk.Frame(kb_outer, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        kb_card.pack(fill="x")
        self.kb_text = scrolledtext.ScrolledText(
            kb_card, height=9, bg=PANEL, fg=TEXT, font=FM,
            relief="flat", insertbackground=ACCENT, state="disabled")
        self.kb_text.pack(fill="both", padx=8, pady=8)

        # Reasoning Trace
        tr_outer = tk.Frame(p, bg=BG); tr_outer.pack(fill="both", expand=True, padx=6, pady=(0, 8))
        tk.Label(tr_outer, text="Reasoning Trace", font=FH, bg=BG, fg=TEXT).pack(anchor="w", pady=(0, 3))
        tr_card = tk.Frame(tr_outer, bg=CARD, highlightthickness=1, highlightbackground=BORDER)
        tr_card.pack(fill="both", expand=True)
        self.trace = scrolledtext.ScrolledText(
            tr_card, bg="#0a0d14", fg=TEXT, font=FTR,
            relief="flat", insertbackground=ACCENT, state="disabled")
        self.trace.pack(fill="both", expand=True, padx=8, pady=8)

        self.trace.tag_config("header",
            foreground=ACCENT,   font=("Segoe UI", 10, "bold"))
        self.trace.tag_config("step",
            foreground=TEXT,     font=("Segoe UI", 10))
        self.trace.tag_config("success",
            foreground=SUCCESS,  font=("Segoe UI", 10, "bold"))
        self.trace.tag_config("fail",
            foreground=DANGER,   font=("Segoe UI", 10, "bold"))
        self.trace.tag_config("conflict",
            foreground=WARNING,  font=("Segoe UI", 10))
        self.trace.tag_config("info",
            foreground=TEXT_DIM, font=("Segoe UI", 9))

    # ── LOAD RULES ─────────────────────────────────────────────────────────────
    def _load_rules(self):
        path = filedialog.askopenfilename(
            title="Select Rules JSON",
            filetypes=[("JSON", "*.json"), ("All", "*.*")])
        if not path: return
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            self.rules = [Rule(x["name"], x["premises"], x["conclusion"])
                          for x in data.get("rules", [])]
            self.lbl_rules.config(text=os.path.basename(path), fg=SUCCESS)
            self._refresh_kb()
        except Exception as e:
            messagebox.showerror("Error", f"Cannot load rules:\n{e}")

    # ── LOAD FACTS ─────────────────────────────────────────────────────────────
    def _load_facts(self):
        path = filedialog.askopenfilename(
            title="Select Facts JSON",
            filetypes=[("JSON", "*.json"), ("All", "*.*")])
        if not path: return
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            self.facts_var.set(", ".join(data.get("facts", [])))
            self.lbl_facts.config(text=os.path.basename(path), fg=SUCCESS)
        except Exception as e:
            messagebox.showerror("Error", f"Cannot load facts:\n{e}")

    # ── REFRESH KB ─────────────────────────────────────────────────────────────
    def _refresh_kb(self):
        self.kb_text.config(state="normal")
        self.kb_text.delete("1.0", "end")
        for r in self.rules:
            self.kb_text.insert("end", f"  {r}\n")
        if not self.rules:
            self.kb_text.insert("end", "  (empty)")
        self.kb_text.config(state="disabled")

    # ── RUN ────────────────────────────────────────────────────────────────────
    def _run(self):
        if not self.rules:
            messagebox.showwarning("No rules", "Please load a Rules file first."); return
        raw = [f.strip() for f in self.facts_var.get().split(",") if f.strip()]
        if not raw:
            messagebox.showwarning("No facts", "Please enter or load initial facts."); return
        goal = self.goal_var.get().strip()
        if not goal:
            messagebox.showwarning("No goal", "Please enter a goal to prove."); return

        self.trace.config(state="normal")
        self.trace.delete("1.0", "end")

        lines = []
        def log(m): lines.append(m)

        if self.chain.get() == "forward":
            _, found = forward_logged(self.rules, list(raw), goal, log)
        else:
            found = backward_chaining(self.rules, list(raw), goal, log)

        for line in lines:
            if line.startswith("═") or "CHAINING" in line:
                tag = "header"
            elif "CONFLICT" in line:
                tag = "conflict"
            elif OK in line or ("GOAL" in line and "NOT" not in line):
                tag = "success"
            elif FAIL in line or "NOT FOUND" in line or "not found" in line:
                tag = "fail"
            elif "Step" in line or "Apply" in line or "add" in line:
                tag = "step"
            else:
                tag = "info"
            self.trace.insert("end", line + "\n", tag)

        self.trace.config(state="disabled")
        self.trace.see("end")

    # ── CLEAR ──────────────────────────────────────────────────────────────────
    def _clear(self):
        self.trace.config(state="normal")
        self.trace.delete("1.0", "end")
        self.trace.config(state="disabled")
        self.facts_var.set("")
        self.goal_var.set("")
        self.rules = []
        self.lbl_rules.config(text="No file selected", fg=TEXT_DIM)
        self.lbl_facts.config(text="No file selected", fg=TEXT_DIM)
        self._refresh_kb()


# ══════════════════════════════════════════════════════════════════════════════
if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()