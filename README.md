# Forward Chaining Lab

This lab implements **Forward Chaining** in Python for rule-based reasoning.

## Algorithms

* **Forward Chaining with Goal:** applies rules until the specified goal is found or no applicable rules remain.
* **Forward Chaining without Goal:** applies rules until no more rules can be applied.

### Conflict Resolution

When multiple rules are applicable:

1. Select the rule with the **highest specificity**.
2. If there is a tie, select the rule with the **smallest index**.

```text
Facts → Applicable Rules → Conflict Resolution
      → Apply Rule → Add Fact → Repeat
```

## Technologies

* Python
* Rule-Based Systems
* Forward Chaining

