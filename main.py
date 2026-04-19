from base.rules import Rule
from chaining.forwrd import forward_chaining


rules = [
    Rule("R1", ["A"], "C"),
    Rule("R2", ["D"], "l"),
    Rule("R3", ["C"], "D"),
    Rule("R4", ["A" , "B"], "G")
]


facts = ["A", "B"]



forward_chaining(rules, facts , "k")


