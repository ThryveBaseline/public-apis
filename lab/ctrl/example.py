"""A worked example with made-up numbers: four configurations of one local model, a tool that announces its state,
and a version change of the tool half way. Standard library only. python3 -s example.py

Replace `run_configuration` and `grade` with real calls. Everything else is the controller's whole interface."""
import random

from controller import Selection

CONFIGS = ["plain", "loop", "tool", "tool+loop"]          # the loop and the tool stay separable: four records
STATES = ["tool_silent", "tool_confident", "tool_abstains"]
# Made-up success rates. After the change the tool is broken wherever it used to be confident.
BEFORE = {"tool_silent": [0.50, 0.60, 0.55, 0.65], "tool_confident": [0.50, 0.60, 0.90, 0.90], "tool_abstains": [0.06, 0.08, 0.04, 0.05]}
AFTER = {"tool_silent": [0.50, 0.60, 0.55, 0.65], "tool_confident": [0.50, 0.60, 0.10, 0.15], "tool_abstains": [0.06, 0.08, 0.04, 0.05]}
SECONDS = [30.0, 32.0, 39.0, 43.0]


def run(policy, seed, items=400, change_at=200):
    world = random.Random(1000 + seed)
    ctrl = Selection(CONFIGS, thompson=True, seed=seed, floor=0.3, probe=0.1)
    right = answered = late_right = late_answered = 0
    for i in range(items):
        if i == change_at:
            for c in ("tool", "tool+loop"):                 # the caller declares the change; nothing is inferred
                ctrl.declare_change(c, version=2, policy=policy)
        state = world.choice(STATES)
        config = ctrl.decide(state)                         # a configuration, or None: abstain
        if config is None:
            continue
        rate = (BEFORE if i < change_at else AFTER)[state][CONFIGS.index(config)]
        success = world.random() < rate                     # run_configuration(...) then grade(...)
        graded = world.random() < 0.5                       # half the answers are never checked
        ctrl.report(state, config, success if graded else None, seconds=SECONDS[CONFIGS.index(config)])
        answered += 1; right += success
        if change_at <= i < change_at + 60:
            late_answered += 1; late_right += success
    return right / answered, answered / items, late_right / max(late_answered, 1), ctrl


if __name__ == "__main__":
    print("policy     accuracy on answered   answered   accuracy in the 60 items after the change")
    for policy in ("carry", "restart", "hedge"):
        rows = [run(policy, s)[:3] for s in range(200)]
        print(f"{policy:<10} {sum(r[0] for r in rows) / 200:>10.3f} {sum(r[1] for r in rows) / 200:>18.3f} {sum(r[2] for r in rows) / 200:>18.3f}")
    ctrl = run("hedge", 0)[3]
    print("\nledger entries of one run:", len(ctrl.ledger), " last three:", ctrl.ledger[-3:])
    print("mean success the controller now expects, by state and configuration:")
    for s in STATES:
        print(f"  {s:<15}" + "  ".join(f"{c}={ctrl.mean(s, c):.2f}" for c in CONFIGS))
    print("seconds per run:", {c: round(ctrl.seconds_per_run(c), 1) for c in CONFIGS})
