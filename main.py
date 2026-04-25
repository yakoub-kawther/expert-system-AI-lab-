from base.rules import Rule
from chaining.forwrd import forward_chaining, forward_chaining_without_goal


rules = [
    Rule("R1", ["A"], "E"),
    Rule("R2", ["A"], "D"),   
    Rule("R3", ["H"], "A"),
    Rule("R4", ["E", "G"], "C"),
    Rule("R5", ["K", "E"], "B"),
    Rule("R6", ["K", "D"], "C"),  
    Rule("R7", ["G", "K", "F"], "A"),
]

facts = ["H", "K", "G"]

forward_chaining_without_goal(rules, facts)