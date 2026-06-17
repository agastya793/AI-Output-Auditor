"""
main.py — AI Output Auditor
Run this file to execute the full audit pipeline.
"""

import sys
import os

# Make sure imports work when run from project root
sys.path.insert(0, os.path.dirname(__file__))

from questions import QUESTIONS
from verifier  import run_verification
from reporter  import generate_report


OUTPUT_PATH = "AI_Audit_Report.xlsx"


def print_banner():
    print("\n" + "="*60)
    print("       AI OUTPUT AUDITOR  —  Factual Accuracy Checker")
    print("="*60)
    print(f"  Questions loaded : {len(QUESTIONS)}")
    print(f"  Categories       : Sports, Movies, Science, History, Geography")
    print(f"  Verification     : Wikipedia API + Fuzzy Matching")
    print(f"  Output           : {OUTPUT_PATH}")
    print("="*60 + "\n")


def print_summary(results: list):
    total    = len(results)
    correct  = sum(1 for r in results if r["verdict"] == "Correct")
    wrong    = sum(1 for r in results if r["verdict"] == "Incorrect")
    partial  = sum(1 for r in results if r["verdict"] == "Partial")
    unverif  = sum(1 for r in results if r["verdict"] == "Unverifiable")
    accuracy = round(correct / total * 100, 1)

    print("\n" + "="*60)
    print("  AUDIT COMPLETE — RESULTS SUMMARY")
    print("="*60)
    print(f"  Total Audited  : {total}")
    print(f"  ✅ Correct      : {correct}")
    print(f"  ❌ Incorrect    : {wrong}")
    print(f"  ⚠️  Partial      : {partial}")
    print(f"  🔍 Unverifiable : {unverif}")
    print(f"  📊 AI Accuracy  : {accuracy}%")
    print("="*60)

    # Per-category breakdown
    categories = sorted(set(r["category"] for r in results))
    print("\n  BREAKDOWN BY CATEGORY:")
    for cat in categories:
        cat_res  = [r for r in results if r["category"] == cat]
        c_correct = sum(1 for r in cat_res if r["verdict"] == "Correct")
        c_acc    = round(c_correct / len(cat_res) * 100, 1)
        bar = "█" * int(c_acc / 10) + "░" * (10 - int(c_acc / 10))
        print(f"  {cat:<12} [{bar}] {c_acc}%")

    # Flag errors
    errors = [r for r in results if r["verdict"] in ("Incorrect", "Partial")]
    if errors:
        print(f"\n  ❌ FLAGGED ISSUES ({len(errors)} found):")
        for e in errors:
            print(f"     Q{e['id']:02d} [{e['verdict']}] {e['question'][:50]}")
            print(f"         AI said: '{e['ai_answer']}'")
            if e['matched_keyword'] != "—":
                print(f"         Expected: '{e['matched_keyword']}'")
    print()


if __name__ == "__main__":
    print_banner()

    print("STEP 1/2  —  Verifying answers against Wikipedia...\n")
    results = run_verification(QUESTIONS, delay=0.3)

    print("\nSTEP 2/2  —  Generating Excel report...\n")
    if os.path.dirname(OUTPUT_PATH):
        os.makedirs(os.path.dirname(OUTPUT_PATH), exist_ok=True)
    generate_report(results, OUTPUT_PATH)

    print_summary(results)
    print(f"\n  📁 Report ready at: {OUTPUT_PATH}\n")
