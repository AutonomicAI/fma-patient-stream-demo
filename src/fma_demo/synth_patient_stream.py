
import random

def generate_events(n, reuse_rate=0.9):
    events = []
    known = []
    for i in range(n):
        if known and random.random() < reuse_rate:
            events.append(random.choice(known))
        else:
            evt = {"hr": random.randint(60,120), "spo2": random.randint(85,100)}
            known.append(evt)
            events.append(evt)
    return events
