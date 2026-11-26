# Examination Result and Grace-Mark Validation
# Evaluates subject-wise pass status, applies grace marks up to per-subject and total
# grace limits without exceeding maximum marks, and computes final classification.


def classify_result(all_passed, percentage):
    """Determines final classification based on pass status and overall percentage."""
    if not all_passed:
        return "Fail (Compartment / Backlogs)"
    if percentage >= 75.0:
        return "Distinction"
    if percentage >= 60.0:
        return "First Class"
    if percentage >= 50.0:
        return "Second Class"
    return "Pass Class"


def evaluate_examination(subjects, total_grace_pool, max_grace_per_subject):
    """
    subjects: list of dicts, each with:
        - 'name': str
        - 'marks': float
        - 'max_marks': float
        - 'pass_marks': float
    total_grace_pool: float (total grace marks available across all subjects)
    max_grace_per_subject: float (maximum grace marks allowed in a single subject)
    """
    remaining_grace = max(0.0, float(total_grace_pool))
    per_subject_cap = max(0.0, float(max_grace_per_subject))

    records = []
    total_raw_marks = 0.0
    total_final_marks = 0.0
    total_max_marks = 0.0
    all_passed = True

    for subj in subjects:
        name = subj["name"].strip().title()
        raw = float(subj["marks"])
        max_m = float(subj["max_marks"])
        pass_m = float(subj["pass_marks"])

        # Clamp initial marks between 0 and max_m for safety
        raw = max(0.0, min(raw, max_m))
        grace_applied = 0.0

        # Apply grace marks only if the student is below pass_marks and grace pool/cap permits
        if raw < pass_m and remaining_grace > 0 and per_subject_cap > 0:
            needed_to_pass = pass_m - raw
            room_below_max = max_m - raw
            grace_applied = min(needed_to_pass, room_below_max, per_subject_cap, remaining_grace)
            remaining_grace -= grace_applied

        final_marks = raw + grace_applied
        passed = final_marks >= pass_m

        if not passed:
            all_passed = False

        total_raw_marks += raw
        total_final_marks += final_marks
        total_max_marks += max_m

        records.append({
            "name": name,
            "raw": raw,
            "grace": grace_applied,
            "final": final_marks,
            "max_marks": max_m,
            "pass_marks": pass_m,
            "status": "PASS" if passed else "FAIL",
        })

    percentage = (total_final_marks / total_max_marks * 100.0) if total_max_marks > 0 else 0.0
    classification = classify_result(all_passed, percentage)

    return {
        "records": records,
        "total_raw_marks": total_raw_marks,
        "total_final_marks": total_final_marks,
        "total_max_marks": total_max_marks,
        "grace_used": total_grace_pool - remaining_grace,
        "grace_remaining": remaining_grace,
        "percentage": percentage,
        "all_passed": all_passed,
        "classification": classification,
    }


def print_result_report(result):
    print("\n" + "=" * 74)
    print("EXAMINATION RESULT & GRACE-MARK VALIDATION REPORT")
    print("=" * 74)
    print(f"{'Subject':<18} | {'Raw':>6} | {'Grace':>6} | {'Final':>6} | {'Max':>6} | {'Pass':>6} | {'Status'}")
    print("-" * 74)

    for r in result["records"]:
        print(
            f"{r['name']:<18} | {r['raw']:>6.1f} | {r['grace']:>6.1f} | "
            f"{r['final']:>6.1f} | {r['max_marks']:>6.1f} | {r['pass_marks']:>6.1f} | {r['status']}"
        )

    print("-" * 74)
    print(f"Total Raw Marks    : {result['total_raw_marks']:.1f} / {result['total_max_marks']:.1f}")
    print(f"Total Grace Used   : {result['grace_used']:.1f} (Remaining Pool: {result['grace_remaining']:.1f})")
    print(f"Total Final Marks  : {result['total_final_marks']:.1f} / {result['total_max_marks']:.1f}")
    print(f"Overall Percentage : {result['percentage']:.2f}%")
    print(f"Final Result       : {'PASSED' if result['all_passed'] else 'FAILED'}")
    print(f"Classification     : {result['classification']}")
    print("=" * 74)


def main():
    num_subjects = int(input("Enter number of subjects: "))
    subjects = []

    for i in range(1, num_subjects + 1):
        print(f"\nSubject #{i}:")
        name = input("  Subject name: ").strip()
        max_marks = float(input("  Maximum marks: "))
        pass_marks = float(input("  Pass marks: "))
        marks = float(input("  Marks obtained: "))
        subjects.append({
            "name": name,
            "max_marks": max_marks,
            "pass_marks": pass_marks,
            "marks": marks,
        })

    total_grace_pool = float(input("\nEnter total available grace marks across all subjects: "))
    max_grace_per_subject = float(input("Enter maximum grace marks allowed per subject: "))

    result = evaluate_examination(
        subjects=subjects,
        total_grace_pool=total_grace_pool,
        max_grace_per_subject=max_grace_per_subject,
    )
    print_result_report(result)


if __name__ == "__main__":
    main()
