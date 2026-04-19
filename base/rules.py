from dataclasses import dataclass


@dataclass
class Rule:
    name: str
    premises: list[str]
    conclusion: str

    def __str__(self) -> str:
        p = " and ".join(self.premises)
        return f"{self.name} : if {p} then {self.conclusion}"

    @property
    def specificity(self) -> int:
        
        return len(self.premises)

    @property
    def index(self) -> int:
        
        return int(self.name[1:])

    def is_applicable(self, facts: list[str]) -> bool:
        if all(p in facts for p in self.premises):
            return True
        else:
            return False
        


r1 = Rule('R1256', ['A', 'B'], 'C')
r2 = Rule('R2', ['B', 'D', 'E'], 'F')
print(r1.index)
print(r1.is_applicable(['A', 'B']))