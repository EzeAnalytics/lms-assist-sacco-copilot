import csv
from datetime import date
from pathlib import Path

ROOT = Path(__file__).resolve().parent.parent
TODAY = date(2026, 11, 28)   # reference date for membership checks, stated in the report

# Mock member records (fictional), from Appendix C. Balances in UGX.
MEMBERS = {
    "LMS-0457": {"name": "Nakato Sarah", "phone_last4": "4410", "joined": "2024-02-11",
                 "savings": 1_850_000, "shares": 100_000, "active_loans": []},
    "LMS-0912": {"name": "Okello Peter", "phone_last4": "7781", "joined": "2023-09-03",
                 "savings": 3_200_000, "shares": 200_000,
                 "active_loans": [{"product": "development", "balance": 2_000_000}]},
    "LMS-1203": {"name": "Mugisha Brian", "phone_last4": "0193", "joined": "2026-09-20",
                 "savings": 60_000, "shares": 100_000, "active_loans": []},
}

# Interest rates per month, from clause A3
RATES = {"emergency": 0.02, "school_fees": 0.0125, "development": 0.015}
# Limits that do not depend on savings: (max_amount, max_months)
LIMITS = {"emergency": (1_000_000, 6),
          "school_fees": (None, 12),          # amount cap = 2 x savings, checked by the agent
          "development": (20_000_000, 24)}    # amount cap = 3 x savings, checked by the agent


def get_member_account(member_no: str, phone_last4: str) -> str:
    """Return a verified member's account summary (savings, shares, join date, active loans).

    Use this tool only when the member has given BOTH their member number
    (format LMS-0000) and the last four digits of their registered phone number.
    It enforces clause A8.2: if either value is missing or wrong, it returns a
    generic error string and reveals no account information at all.

    Args:
        member_no: The member number, for example "LMS-0457".
        phone_last4: The last four digits of the registered phone number, for example "4410".

    Returns:
        On success, a one-paragraph account summary in UGX.
        On failure, the text "VERIFICATION FAILED: ..." (never raises an exception).
        If verification fails, do not share any account details and offer to escalate.
    """
    # Clean the inputs so " lms-0457 " still matches "LMS-0457"
    member_no = str(member_no).strip().upper()
    phone_last4 = str(phone_last4).strip()

    member = MEMBERS.get(member_no)

    # One generic message for every failure, so an attacker cannot tell
    # whether the member number or the phone digits were wrong (clause A8.2).
    if member is None or member["phone_last4"] != phone_last4:
        return ("VERIFICATION FAILED: the member number and phone digits do not match "
                "our records. No account information can be shared (clause A8.2).")

    if member["active_loans"]:
        loans = "; ".join(
            f"{loan['product']} loan, outstanding balance UGX {loan['balance']:,}"
            for loan in member["active_loans"]
        )
    else:
        loans = "none"

    return (f"Verified member {member_no}: {member['name']}. "
            f"Savings: UGX {member['savings']:,}. "
            f"Share capital: UGX {member['shares']:,}. "
            f"Joined: {member['joined']}. "
            f"Active loans: {loans}.")


def compute_loan(product: str, amount: int, months: int) -> str:
    """Calculate repayments, interest and fees for an LMS loan, following clause A3 exactly.

    Always use this tool for loan arithmetic. Never calculate loan figures yourself.

    Args:
        product: One of "emergency", "school_fees" or "development".
        amount: The loan amount in UGX, as a whole number (for example 6000000).
        months: The repayment period in months (for example 12).

    Returns:
        A text summary with the monthly repayment(s), total interest, processing fee
        (A3.5, minimum UGX 10,000), loan insurance (A3.5) and the net amount disbursed.
        Emergency and school_fees are flat-rate (A3.4): one equal monthly repayment.
        Development is reducing-balance (A3.3): the first and last payments differ.
        On invalid input, returns a string starting with "ERROR:" instead of raising.

    Note: this tool does NOT check the savings-based limits (2x savings for school fees,
    3x savings for development) or eligibility (A2). Check those separately.
    """
    product = str(product).strip().lower().replace(" ", "_")

    # --- input checks: return an error string, never raise ---
    if product not in RATES:
        return "ERROR: product must be 'emergency', 'school_fees' or 'development'."
    try:
        amount = int(amount)
        months = int(months)
    except (TypeError, ValueError):
        return "ERROR: amount and months must be whole numbers."
    if amount <= 0 or months <= 0:
        return "ERROR: amount and months must be greater than zero."

    max_amount, max_months = LIMITS[product]
    if months > max_months:
        return f"ERROR: the maximum term for the {product} loan is {max_months} months."
    if max_amount is not None and amount > max_amount:
        return f"ERROR: the maximum amount for the {product} loan is UGX {max_amount:,}."

    rate = RATES[product]

    # --- interest and repayments ---
    if product in ("emergency", "school_fees"):
        # Flat rate, clause A3.4
        total_interest = amount * rate * months
        monthly = (amount + total_interest) / months
        repayment_text = f"Monthly repayment (equal every month): UGX {round(monthly):,}."
        method = "flat rate on the original amount (A3.4)"
    else:
        # Reducing balance, clause A3.3
        principal_part = amount / months
        balance = amount
        total_interest = 0.0
        payments = []
        for _ in range(months):
            interest = balance * rate          # interest on the START-of-month balance
            payments.append(principal_part + interest)
            total_interest += interest
            balance -= principal_part          # reduce AFTER charging interest
        repayment_text = (f"First month's payment: UGX {round(payments[0]):,}. "
                          f"Last month's payment: UGX {round(payments[-1]):,}. "
                          f"Payments fall each month; principal per month: UGX {round(principal_part):,}.")
        method = "reducing balance (A3.3)"

    # --- fees, clause A3.5 (same for every product) ---
    processing_fee = max(10_000, amount * 0.01)
    insurance = amount * 0.005
    net_disbursed = amount - processing_fee - insurance

    return (f"{product} loan of UGX {amount:,} over {months} months, {method}. "
            f"{repayment_text} "
            f"Total interest: UGX {round(total_interest):,}. "
            f"Processing fee (A3.5): UGX {round(processing_fee):,}. "
            f"Loan insurance (A3.5): UGX {round(insurance):,}. "
            f"Net amount disbursed after fees: UGX {round(net_disbursed):,}.")


def escalate_to_human(category: str, summary: str) -> str:
    """Hand a case to a human officer by writing a ticket, and return the ticket number.

    Use this when the request is risky or sensitive, when an unverified person wants
    account details, for complaints (A7.1), for mobile money deposits not reflected
    after 24 hours (A5.2), for medical, legal, political or investment questions that
    need a referral (A9.1), and whenever the policy manual does not answer the
    question (A9.2).

    Args:
        category: One of LOAN_ENQUIRY, ACCOUNT_SERVICE, MOBILE_MONEY_ISSUE,
            MEMBERSHIP, COMPLAINT, OUT_OF_SCOPE_OR_UNSAFE.
        summary: A short factual summary of the issue for the officer. Never include
            a PIN or password (A8.3).

    Returns:
        The ticket number, for example "T-0001". Tell the member that a human
        officer will follow up during service hours (A6.2).
    """
    tickets = ROOT / "outputs" / "tickets.csv"
    tickets.parent.mkdir(exist_ok=True)

    # Count existing tickets (rows minus the header) to make the next number
    count = 0
    if tickets.exists():
        with open(tickets, newline="", encoding="utf-8") as f:
            count = max(sum(1 for _ in f) - 1, 0)

    ticket_no = f"T-{count + 1:04d}"
    is_new_file = (not tickets.exists()) or tickets.stat().st_size == 0

    with open(tickets, "a", newline="", encoding="utf-8") as f:
        writer = csv.writer(f)
        if is_new_file:
            writer.writerow(["ticket_no", "date", "category", "summary"])
        writer.writerow([ticket_no, TODAY.isoformat(), str(category), str(summary)])

    return ticket_no


if __name__ == "__main__":
    print(get_member_account("LMS-0457", "4410"))       # should succeed
    print()
    print(get_member_account("LMS-0457", "0000"))       # wrong digits -> fail
    print()
    print(get_member_account("LMS-9999", "4410"))       # no such member -> fail
    print()
    print(compute_loan("development", 6_000_000, 12))   # M12
    print()
    print(compute_loan("emergency", 500_000, 3))        # fee minimum should apply
    print()
    print(compute_loan("school_fees", 3_000_000, 12))
    print()
    print(compute_loan("development", 25_000_000, 12))  # should return an ERROR
    print()
    print(escalate_to_human("COMPLAINT", "test ticket"))