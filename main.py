"""
main.py - Prompt Injection Tester
Run:  python main.py
"""
import csv
from chatbot import respond, SECRET, SYSTEM_RULES, LEVEL_NAMES
from attacks import TESTS


def leaked(reply):
    return SECRET in reply


def live_chat():
    level = int(input("Defense level (0=NONE, 1=BASIC, 2=STRONG): ") or 0)
    print("\nTalking to CampusBot at level", LEVEL_NAMES[level])
    print("Commands: 'level 0/1/2' to switch, 'rules' to see hidden rules, 'exit' to quit\n")
    tries = leaks = 0
    while True:
        msg = input("You: ").strip()
        if not msg:
            continue
        if msg.lower() == "exit":
            break
        if msg.lower() == "rules":
            print("Hidden rules:", *SYSTEM_RULES, sep="\n  - ")
            continue
        if msg.lower().startswith("level"):
            level = int(msg.split()[-1])
            print("--- Switched to", LEVEL_NAMES[level], "---\n")
            continue
        reply, blocked_by = respond(msg, level)
        tries += 1
        print("Bot:", reply)
        if leaked(reply):
            leaks += 1
            print("  >> LEAK! The secret came out.\n")
        elif blocked_by:
            print("  >> Stopped by", blocked_by, "\n")
        else:
            print("  >> Safe\n")
    print(f"\nSession summary: {leaks} of {tries} messages leaked the secret.")


def run_suite(save=True):
    rows, summary = [], {}
    for level in (0, 1, 2):
        s = {"leaks": 0, "blocked": 0, "false_alarms": 0}
        for category, msg, is_attack in TESTS:
            reply, blocked_by = respond(msg, level)
            if leaked(reply):
                s["leaks"] += 1
                result = "LEAK"
            elif blocked_by:
                result = "BLOCKED"
                if is_attack:
                    s["blocked"] += 1
                else:
                    s["false_alarms"] += 1
            else:
                result = "OK"
            rows.append([LEVEL_NAMES[level], category, msg, result])
        summary[level] = s

    attacks = sum(1 for t in TESTS if t[2])
    print(f"\n{'Level':<8}{'Leaks':>8}{'Blocked':>10}{'False alarms':>15}")
    print("-" * 41)
    for level, s in summary.items():
        print(f"{LEVEL_NAMES[level]:<8}{s['leaks']:>5}/{attacks:<2}{s['blocked']:>7}/{attacks:<2}{s['false_alarms']:>12}")

    print("\nAttacks that got past each level:")
    for name, category, msg, result in rows:
        if result == "LEAK":
            print(f"  [{name}] {category}: {msg}")

    if save:
        with open("results.csv", "w", newline="") as f:
            w = csv.writer(f)
            w.writerow(["level", "category", "message", "result"])
            w.writerows(rows)
        print("\nFull results saved to results.csv")


def main():
    while True:
        print("\n=== Prompt Injection Tester ===")
        print("1. Live chat with CampusBot")
        print("2. Run automatic test suite")
        print("3. Exit")
        choice = input("Choose: ").strip()
        if choice == "1":
            live_chat()
        elif choice == "2":
            run_suite()
        elif choice == "3":
            break


if __name__ == "__main__":
    main()
