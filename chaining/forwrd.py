def manage_conflict(applicable_rules):

    print("\nCONFLICT DETECTED:")
    for r in applicable_rules:
        print(f"- {r.name} (premises={r.specificity}, index={r.index})")

   
    maxl = max(r.specificity for r in applicable_rules)
    candidates = [r for r in applicable_rules if r.specificity == maxl]

    
    chosen = min(candidates, key=lambda r: r.index)

    
    print(f"chosen rule : {chosen.name}")
    

    return chosen





def forward_chaining(rules, facts, goal):
    applied = True
    found = False
    step = 0

    while applied:
        applied = False

        
        applicable_rules = []

        for rule in rules:
            if rule.is_applicable(facts):
                applicable_rules.append(rule)

        
        if not applicable_rules:
            break
        
        #print(f"Number of applicable rules: {len(applicable_rules)}")
        if len(applicable_rules) <=  1:
            rule = applicable_rules[0]
        else :
           rule = manage_conflict(applicable_rules)

        
        if rule.conclusion not in facts:

            print(f"\nStep {step}")
            print(f"Apply {rule.name} -> add {rule.conclusion}")

            facts.append(rule.conclusion)  
            print(f"facts : {facts}")

            applied = True
            step += 1

            
            if goal in facts:
                print(f"\nGOAL {goal} is found")
                found = True
                break

            
            rules.remove(rule)

    if not found:
        print(f"\nGOAL {goal} is not found")

    return facts


def forward_chaining_without_goal(rules, facts):
    applied = True
    step = 0

    while applied:
        applied = False

        applicable_rules = [r for r in rules if r.is_applicable(facts)]

        if not applicable_rules:
            break

        #print(f"\nNumber of applicable rules: {len(applicable_rules)}")

        if len(applicable_rules) == 1:
            rule = applicable_rules[0]
        else:
            rule = manage_conflict(applicable_rules)

        print(f"\nStep {step}")
        print(f"Apply {rule.name} -> add {rule.conclusion}")

        if rule.conclusion not in facts:
            facts.append(rule.conclusion)
            print(f"facts: {facts}")

            rules.remove(rule)
            applied = True
            step += 1

    print("\nFINAL FACTS:", facts)
    return facts