"""Module 4: the claim decision, in plain Python. No AI call, no files, no database.

claim_decision.py (given) gathers everything this function needs and calls it.
"""

from datetime import date


def decide_claim(claim: dict, rules: dict, earlier_claims: list[dict], today: date) -> dict:
    """Decide one confirmed claim with three rules.

    claim: employee_id, grade (a text such as "3", or "" if unknown), vendor,
           expense_date (YYYY-MM-DD), amount (rupees, a number).
    rules: {"meal_limit": {"1": 1500.0, "2": 2000.0, "3": 2500.0}, "max_age_days": 30}
    earlier_claims: this employee's claims already on file, each with vendor and expense_date.
    today: the course's business date.

    The three rules, in this order:
    - FIN-001 meal limit: amount at or under the limit for the employee's grade passes.
    - FIN-003 deadline: an expense at most max_age_days old passes (30 days passes, 31 fails).
    - FIN-008 duplicate: refused if an earlier claim has the same vendor and date. Vendors match
      ignoring capitals and extra spaces ("Cafe  Aroma" is "CAFE AROMA"). Build a set of
      (vendor, date) pairs from earlier_claims, so each check is one lookup.

    Return {"decision": ..., "decided_by": ..., "checks": [...]}:
    - "refused" with decided_by "FIN-008" if a duplicate, else "FIN-003" if past the deadline;
    - "approved" with decided_by "AUTO-001" only if all three rules pass;
    - otherwise "manager_review" with decided_by "" (for example over the meal limit, or no
      limit known for the grade): anything not clearly fine goes to a person, never to approval.
    Each check is {"rule_id": ..., "name": ..., "checked": "<what was compared>", "passed": True/False}.
    """
    checks = []
    
    def _rupees(amount: float) -> str:
        """Format amount as rupees."""
        if float(amount).is_integer():
            return f"₹{amount:,.0f}"
        return f"₹{amount:,.2f}"
    
    def normalize_vendor(vendor: str) -> str:
        """Normalize vendor name: lowercase with collapsed spaces."""
        return " ".join(vendor.lower().split())
    
    # Parse expense date
    expense_date_obj = date.fromisoformat(claim["expense_date"])
    
    # FIN-001: Check meal limit by grade
    grade = claim["grade"]
    limit = rules["meal_limit"].get(grade)
    amount = claim["amount"]
    
    if limit is None:
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit by grade",
            "checked": f"grade {grade or '(empty)'}: no limit found",
            "passed": False
        })
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    
    if amount > limit:
        checks.append({
            "rule_id": "FIN-001",
            "name": "Meal limit by grade",
            "checked": f"{_rupees(amount)} against limit {_rupees(limit)} for grade {grade}",
            "passed": False
        })
        return {"decision": "manager_review", "decided_by": "", "checks": checks}
    
    checks.append({
        "rule_id": "FIN-001",
        "name": "Meal limit by grade",
        "checked": f"{_rupees(amount)} against limit {_rupees(limit)} for grade {grade}",
        "passed": True
    })
    
    # FIN-003: Check deadline
    max_age_days = rules["max_age_days"]
    age_days = (today - expense_date_obj).days
    deadline_passed = age_days <= max_age_days
    
    checks.append({
        "rule_id": "FIN-003",
        "name": "Expense within deadline",
        "checked": f"{age_days} days old, deadline is {max_age_days} days",
        "passed": deadline_passed
    })
    
    # FIN-008: Check for duplicate
    earlier_set = {(normalize_vendor(c["vendor"]), c["expense_date"]) for c in earlier_claims}
    current_vendor_norm = normalize_vendor(claim["vendor"])
    current_pair = (current_vendor_norm, claim["expense_date"])
    
    if current_pair in earlier_set:
        checks.append({
            "rule_id": "FIN-008",
            "name": "Not a duplicate",
            "checked": f"vendor \"{claim['vendor']}\" on {claim['expense_date']}: found in earlier claims",
            "passed": False
        })
        return {"decision": "refused", "decided_by": "FIN-008", "checks": checks}
    
    checks.append({
        "rule_id": "FIN-008",
        "name": "Not a duplicate",
        "checked": f"vendor \"{claim['vendor']}\" on {claim['expense_date']}: not in earlier claims",
        "passed": True
    })
    
    # Check if deadline passed after checking for duplicate
    if not deadline_passed:
        return {"decision": "refused", "decided_by": "FIN-003", "checks": checks}
    
    # All three checks passed
    return {"decision": "approved", "decided_by": "AUTO-001", "checks": checks}
