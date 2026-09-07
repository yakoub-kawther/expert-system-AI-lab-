import tkinter as tk
from tkinter import filedialog, messagebox, scrolledtext
import json
import os
import sys
import io

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from base.rules       import Rule
from chaining.forwrd  import forward_chaining, forward_chaining_without_goal, manage_conflict
from chaining.backwrd import backchain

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

FT  = ("Segoe UI", 20, "bold")
FH  = ("Segoe UI", 11, "bold")
FB  = ("Segoe UI", 10)
FS  = ("Segoe UI",  9)
FM  = ("Segoe UI", 10)
FTR = ("Segoe UI", 10)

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
#  WRAPPERS  — capture print() output and feed it line by line into log()
# ══════════════════════════════════════════════════════════════════════════════

def _capture(fn, *args):
    """Run fn(*args), capture all print() calls, return (result, [lines])."""
    buf = io.StringIO()
    old, sys.stdout = sys.stdout, buf
    result = fn(*args)
    sys.stdout = old
    return result, buf.getvalue().splitlines()


def forward_logged(rules, facts, goal, log):
    """forward_chaining() WITH a goal."""
    result, lines = _capture(forward_chaining, rules, list(facts), goal)
    for l in lines: log(l)
    return result, (goal in result)


def forward_no_goal_logged(rules, facts, log):
    """forward_chaining_without_goal() — derives everything possible."""
    result, lines = _capture(forward_chaining_without_goal, rules, list(facts))
    for l in lines: log(l)
    return result                   # final facts list


def backward_logged(rules, facts, goal, log):
    """backchain() with full conflict resolution and backtracking."""
    # backchain expects a set of facts
    result, lines = _capture(backchain, goal, rules, set(facts))
    for l in lines: log(l)
    return result                   # True / False


# ══════════════════════════════════════════════════════════════════════════════
#  APP
# ══════════════════════════════════════════════════════════════════════════════
class App:
    def __init__(self, root):
        self.root  = root
        self.rules = []

        root.title("Expert System Shell — Order 0")
        root.configure(bg=BG)
        root.geometry("1150x730")
        root.minsize(900, 600)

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
        body.columnconfigure(0, weight=4, minsize=390)
        body.columnconfigure(1, weight=6, minsize=420)
        body.rowconfigure(0, weight=1)

        self._left_frame  = tk.Frame(body, bg=BG)
        self._right_frame = tk.Frame(body, bg=BG)
        self._left_frame .grid(row=0, column=0, sticky="nsew", padx=(8, 4), pady=8)
        self._right_frame.grid(row=0, column=1, sticky="nsew", padx=(4, 8), pady=8)

        self._left(self._left_frame)
        self._right(self._right_frame)

    # ── LEFT ───────────────────────────────────────────────────────────────────
    def _left(self, p):

        # 1 · Rules file
        s1 = section(p, "1 · Upload Rules File")
        r1 = tk.Frame(s1, bg=CARD); r1.pack(fill="x", padx=10, pady=8)
        self.lbl_rules = tk.Label(r1, text="No file selected",
                                   font=FS, bg=CARD, fg=TEXT_DIM, anchor="w", width=28)
        self.lbl_rules.pack(side="left")
        btn(r1, "⬆  Browse", self._load_rules, width=9).pack(side="left", padx=(6, 0))

        # 2 · Facts file / manual entry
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

        # 3 · Chaining mode  — all 3 options active
        s3 = section(p, "3 · Choose a Chaining Mode")
        r3 = tk.Frame(s3, bg=CARD); r3.pack(padx=10, pady=8, anchor="w")
        self.chain = tk.StringVar(value="forward")

        modes = [
            ("Forward  (with goal)",  "forward"),
            ("Forward  (no goal)",    "forward_no_goal"),
            ("Backward",              "backward"),
        ]
        for label, value in modes:
            tk.Radiobutton(
                r3, text=label,
                variable=self.chain, value=value,
                command=self._on_mode_change,
                bg=CARD, fg=TEXT, selectcolor=ACCENT2,
                activebackground=CARD, font=FB
            ).pack(side="left", padx=(0, 10))

        # 4 · Goal  (hidden in "forward_no_goal" mode)
        self._goal_outer = tk.Frame(p, bg=BG)
        self._goal_outer.pack(fill="x")

        s4_inner = tk.Frame(self._goal_outer, bg=BG)
        s4_inner.pack(fill="x", padx=6, pady=(0, 8))
        tk.Label(s4_inner, text="4 · Goal to Prove",
                 font=FH, bg=BG, fg=TEXT).pack(anchor="w", pady=(0, 3))
        s4_card = tk.Frame(s4_inner, bg=CARD,
                           highlightthickness=1, highlightbackground=BORDER)
        s4_card.pack(fill="x")
        self.goal_var = tk.StringVar()
        tk.Entry(s4_card, textvariable=self.goal_var, bg=PANEL, fg=TEXT, font=FM,
                 insertbackground=ACCENT, relief="flat",
                 highlightthickness=1, highlightcolor=ACCENT,
                 highlightbackground=BORDER).pack(fill="x", padx=10, pady=8)

        # RUN / CLEAR
        br = tk.Frame(p, bg=BG); br.pack(fill="x", padx=6, pady=(6, 0))
        btn(br, "▶  RUN",   self._run,   color=SUCCESS, width=12).pack(side="left")
        btn(br, "✖  CLEAR", self._clear, color=DANGER,  width=9 ).pack(side="left", padx=(8, 0))

    # ── RIGHT ──────────────────────────────────────────────────────────────────
    def _right(self, p):
        kb_outer = tk.Frame(p, bg=BG); kb_outer.pack(fill="x", padx=6, pady=(0, 8))
        tk.Label(kb_outer, text="Knowledge Base",
                 font=FH, bg=BG, fg=TEXT).pack(anchor="w", pady=(0, 3))
        kb_card = tk.Frame(kb_outer, bg=CARD,
                           highlightthickness=1, highlightbackground=BORDER)
        kb_card.pack(fill="x")
        self.kb_text = scrolledtext.ScrolledText(
            kb_card, height=9, bg=PANEL, fg=TEXT, font=FM,
            relief="flat", insertbackground=ACCENT, state="disabled")
        self.kb_text.pack(fill="both", padx=8, pady=8)

        tr_outer = tk.Frame(p, bg=BG)
        tr_outer.pack(fill="both", expand=True, padx=6, pady=(0, 8))
        tk.Label(tr_outer, text="Reasoning Trace",
                 font=FH, bg=BG, fg=TEXT).pack(anchor="w", pady=(0, 3))
        tr_card = tk.Frame(tr_outer, bg=CARD,
                           highlightthickness=1, highlightbackground=BORDER)
        tr_card.pack(fill="both", expand=True)
        self.trace = scrolledtext.ScrolledText(
            tr_card, bg="#0a0d14", fg=TEXT, font=FTR,
            relief="flat", insertbackground=ACCENT, state="disabled")
        self.trace.pack(fill="both", expand=True, padx=8, pady=8)

        self.trace.tag_config("header",   foreground=ACCENT,   font=("Segoe UI", 10, "bold"))
        self.trace.tag_config("step",     foreground=TEXT,     font=("Segoe UI", 10))
        self.trace.tag_config("success",  foreground=SUCCESS,  font=("Segoe UI", 10, "bold"))
        self.trace.tag_config("fail",     foreground=DANGER,   font=("Segoe UI", 10, "bold"))
        self.trace.tag_config("conflict", foreground=WARNING,  font=("Segoe UI", 10))
        self.trace.tag_config("info",     foreground=TEXT_DIM, font=("Segoe UI", 9))

    # ── MODE CHANGE — show / hide the goal field ────────────────────────────────
    def _on_mode_change(self):
        if self.chain.get() == "forward_no_goal":
            self._goal_outer.pack_forget()
        else:
            self._goal_outer.pack(fill="x")

    # ── LOAD RULES ─────────────────────────────────────────────────────────────
    def _load_rules(self):
        """
        Expected rules.json format:
        {
          "rules": [
            { "name": "R1",  "premises": ["A", "B"], "conclusion": "C" },
            { "name": "R2",  "premises": ["C"],       "conclusion": "D" }
          ]
        }
        Rule name must start with a letter then digits (e.g. R1, R12)
        because Rule.index does int(name[1:]).
        """
        path = filedialog.askopenfilename(
            title="Select Rules JSON",
            filetypes=[("JSON", "*.json"), ("All", "*.*")])
        if not path: return
        try:
            with open(path, encoding="utf-8") as f:
                data = json.load(f)
            self.rules = [
                Rule(x["name"], x["premises"], x["conclusion"])
                for x in data.get("rules", [])
            ]
            self.lbl_rules.config(text=os.path.basename(path), fg=SUCCESS)
            self._refresh_kb()
        except Exception as e:
            messagebox.showerror("Error", f"Cannot load rules:\n{e}")

    # ── LOAD FACTS ─────────────────────────────────────────────────────────────
    def _load_facts(self):
        """
        Expected facts.json format:
        {
          "facts": ["A", "B"]
        }
        """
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
        # ── validation ────────────────────────────────────────────────────────
        if not self.rules:
            messagebox.showwarning("No rules", "Please load a Rules file first.")
            return

        raw = [f.strip() for f in self.facts_var.get().split(",") if f.strip()]
        if not raw:
            messagebox.showwarning("No facts", "Please enter or load initial facts.")
            return

        mode = self.chain.get()
        goal = self.goal_var.get().strip()

        if mode != "forward_no_goal" and not goal:
            messagebox.showwarning("No goal", "Please enter a goal to prove.")
            return

        # ── clear trace ───────────────────────────────────────────────────────
        self.trace.config(state="normal")
        self.trace.delete("1.0", "end")

        lines = []
        def log(m): lines.append(m)

        # ── dispatch to the right engine ──────────────────────────────────────
        if mode == "forward":
            # forward_chaining mutates the rules list, so pass a copy
            _, found = forward_logged(self.rules[:], raw, goal, log)
            verdict  = (OK,   f"Goal '{goal}' FOUND in derived facts.",  "success") if found \
                  else (FAIL, f"Goal '{goal}' NOT found.",                "fail")

        elif mode == "forward_no_goal":
            # derive everything; no goal to check
            final = forward_no_goal_logged(self.rules[:], raw, log)
            log(f"\nAll derived facts: {final}")
            verdict = (OK, f"Derivation complete — {len(final)} facts known.", "success")

        else:  # backward
            found   = backward_logged(self.rules, raw, goal, log)
            verdict = (OK,   f"Goal '{goal}' PROVED.",            "success") if found \
                 else (FAIL, f"Goal '{goal}' could NOT be proved.", "fail")

        # ── colour each trace line ────────────────────────────────────────────
        for line in lines:
            low = line.lower()
            if "═" in line or ("goal" in low and "step" not in low and "sub" not in low):
                tag = "header"
            elif "conflict" in low:
                tag = "conflict"
            elif "proved" in low or ("found" in low and "not" not in low) or "[ok]" in low:
                tag = "success"
            elif "fail" in low or "backtrack" in low or "not found" in low or "cannot" in low:
                tag = "fail"
            elif "step" in low or "apply" in low or "add" in low or "restored" in low:
                tag = "step"
            else:
                tag = "info"
            self.trace.insert("end", line + "\n", tag)

        # ── final verdict banner ───────────────────────────────────────────────
        icon, msg, tag = verdict
        self.trace.insert("end", f"\n  {icon}  {msg}\n", tag)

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
        self.chain.set("forward")
        self._goal_outer.pack(fill="x")   # restore goal field if it was hidden
        self.lbl_rules.config(text="No file selected", fg=TEXT_DIM)
        self.lbl_facts.config(text="No file selected", fg=TEXT_DIM)
        self._refresh_kb()


# ══════════════════════════════════════════════════════════════════════════════
