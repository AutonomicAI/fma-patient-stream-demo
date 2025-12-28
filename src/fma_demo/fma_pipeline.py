
def run_fma(events, route_cost=1, admit_cost=50):
    cost = 0
    sidecar = set()
    cold = 0
    for e in events:
        key = tuple(e.items())
        cost += route_cost + 1
        if key not in sidecar:
            cost += admit_cost
            sidecar.add(key)
            cold += 1
    return cost, cold
