
from .forwrd import manage_conflict



def order_rules(candidates):

    chosen = manage_conflict(candidates) if len(candidates) > 1 else candidates[0]
    rest   = sorted([r for r in candidates if r is not chosen],
                    key=lambda r: (-r.specificity, r.index))
    return [chosen] + rest
 
 

# def apply_rule(rule, goal, stack, derived):
    
#     derived.add(goal)
#     stack.pop()
#     for premise in reversed(rule.premises):
#         stack.append({"goal": premise})
#     print(f"  Applying {rule}")


# def manage_conflict(applicable_rules):
#     print("\nCONFLICT DETECTED:")
#     for r in applicable_rules:
#         print(f"- {r.name} (premises={r.specificity}, index={r.index})")
#     maxl = max(r.specificity for r in applicable_rules)
#     candidates = [r for r in applicable_rules if r.specificity == maxl]
#     chosen = min(candidates, key=lambda r: r.index)
#     print(f"chosen rule : {chosen.name}")
#     return chosen
 
def backchain(goal, rules, facts):
    
 
    
    conflicts    = {}
    conflict_seq = [0]   
 
    def new_conflict(goal_name, remaining, stack_snap, derived_snap):
        cid = conflict_seq[0]
        conflict_seq[0] += 1
        conflicts[cid] = {
            "goal":        goal_name,
            "remaining":   remaining,
            "stack_snap":  stack_snap,
            "derived_snap": derived_snap,
        }
        return cid
 
    
    stack   = [(goal, None)]
    derived = set(facts)
    step    = 0
 
    print(f"\n{'='*52}")
    print(f"  Goal : {goal}")
    print(f"  Facts: {sorted(facts)}")
    print(f"{'='*52}")
 
    while stack:
        step   += 1
        current, pushed_by = stack[-1]
        display = [s for s, _ in stack]
 
        print(f"\n[Step {step}]  stack = {display}")
        print(f"            top   = '{current}'")
 
        
        if current in derived:
            print(f"  '{current}' is already known -> pop")
            stack.pop()
            continue
 
        
        candidates = [r for r in rules if r.conclusion == current]
 
        # backtrack
        if not candidates:
            print(f"  '{current}' has no rule and is not a fact -> BACKTRACK")
 
            
            cid = pushed_by
            while cid is not None:
                cp = conflicts.get(cid)
                if cp is None:
                    cid = None
                    break
                if cp["remaining"]:
                    break
                
                del conflicts[cid]
                cid = None
                
                if conflicts:
                    cid = max(conflicts.keys())   
                break
 
            if cid is None or cid not in conflicts or not conflicts[cid]["remaining"]:
                # try any remaining conflict from most recent to oldest
                remaining_cids = sorted([c for c in conflicts if conflicts[c]["remaining"]],
                                        reverse=True)
                if not remaining_cids:
                    print("\n[FAIL] Goal cannot be proved.")
                    return False
                cid = remaining_cids[0]
 
            cp     = conflicts[cid]
            chosen = cp["remaining"].pop(0)
 
            # restore state
            stack.clear()
            stack.extend(cp["stack_snap"])
            derived.clear()
            derived.update(cp["derived_snap"])
 
            step += 1
            print(f"\n[Step {step}]  Restored to conflict on '{cp['goal']}' -> trying {chosen}")
 
            # expand with chosen rule — premises tagged with this conflict id
            derived.add(cp["goal"])
            stack.pop()   # remove the conflict goal
            for p in reversed(chosen.premises):
                stack.append((p, cid))
 
            if not cp["remaining"]:
                del conflicts[cid]
            continue
 
        
        if len(candidates) == 1:
            chosen = candidates[0]
            print(f"  Applying {chosen}")
            derived.add(current)
            stack.pop()
            # premises inherit the same conflict_id as current
            for p in reversed(chosen.premises):
                stack.append((p, pushed_by))
            continue
 
        
        chosen = manage_conflict(candidates)
        rest   = sorted([r for r in candidates if r is not chosen],
                        key=lambda r: (-r.specificity, r.index))
 
        
        cid = new_conflict(current, rest, list(stack), set(derived))
 
        print(f"  Applying {chosen}")
        derived.add(current)
        stack.pop()
        
        for p in reversed(chosen.premises):
            stack.append((p, cid))
        continue
 
    print(f"\n{'='*52}")
    print(f"   Goal '{goal}' is PROVED!")
    print(f"{'='*52}\n")
    return True