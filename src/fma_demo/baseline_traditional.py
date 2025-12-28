
def run_baseline(events, train_cost=10000):
    cost = 0
    seen = set()
    for e in events:
        key = tuple(e.items())
        cost += 1
        if key not in seen:
            cost += train_cost
            seen.add(key)
    return cost
