from base.rules import Rule
from chaining.forwrd import forward_chaining , forward_chaining_without_goal 
from chaining.backwrd import backchain
import interface


# rules = [
#     Rule("R1", ["A"], "E"),
#     Rule("R2", ["B"], "D"),
#     Rule("R3", ["H"], "A"),
#     Rule("R4", ["E", "G"], "C"),
#     Rule("R5", ["K", "E"], "B"),
#     Rule("R6", ["D", "K"], "C"),
#     Rule("R7", ["G", "K", "F"], "A"),
   
# ]

# facts = ["H", "K"]

# forward_chaining(rules, facts, "C")
# forward_chaining_without_goal(rules, facts)

rules = [
     Rule("R1",  ["B", "A"],       "C"),
    Rule("R2",  ["B", "E"],       "F"),
    Rule("R3",  ["A", "C", "F"], "K"),
    Rule("R4",  ["C", "E"],       "G"),
    Rule("R5",  ["D"],            "B"),
    Rule("R6",  ["K", "H", "D"], "G"),
    Rule("R7",  ["C"],            "F"),
    Rule("R8",  ["D"],            "C"),
    Rule("R9",  ["A", "C", "B"], "C"),
    Rule("R10", ["D", "B"],       "G"),
]
facts = {"A", "D"}

backchain("G", rules, facts)



# rules = [
#     Rule("R1",  ["O", "S", "L"], "R"),
#     Rule("R2",  ["T", "R"],      "M"),
#     Rule("R3",  ["U", "O"],      "S"),
#     Rule("R4",  ["L", "M", "P"], "N"),
#     Rule("R5",  ["S", "P"],      "M"),
#     Rule("R6",  ["O"],           "U"),
#     Rule("R7",  ["T"],           "S"),
#     Rule("R8",  ["S"],           "L"),
#     Rule("R9",  ["U", "T"],      "M"),
#     Rule("R10", ["U", "L"],      "N"),
# ]
 
# facts = {"O", "T"}
# backchain("N", rules, facts)

from interface import App
import tkinter as tk
if __name__ == "__main__":
    root = tk.Tk()
    App(root)
    root.mainloop()


