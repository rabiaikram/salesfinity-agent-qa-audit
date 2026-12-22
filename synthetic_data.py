"""100% synthetic fixtures: .example domains, 555-01xx numbers, fake ObjectIds."""
USER_ID = "a1b2c3d4e5f6a7b8c9d0e1f2"
ALLOWED_LOG_KEYS = {"filters[user_ids][]", "filters[contact_ids]", "filters[contact_list_ids]",
                    "filters[start_date]", "filters[end_date]", "page", "limit"}
KEY = "maya@northwind.example"

LIST_A = [{"email": KEY, "phone": "(212) 555-0142"},
          {"email": "leo@bluepeak.example", "phone": "+1 415 555 0119"}]
LIST_B = [{"email": "MAYA@northwind.example ", "phone": "212-555-0142"},
          {"email": "ira@cedar.example", "phone": "312.555.0177"}]
DIRTY_CONTACT = {"first_name": "Maya", "last_name": "Chen", "email": KEY, "company": "Northwind",
                 "website": "https://www.Northwind.example/about?ref=demo", "phone": "(212) 555-0142"}
CALLS = [{"user_id": USER_ID}] * 12 + [{"user_id": "f" * 24}] * 228
ACTIVE_USERS = [USER_ID]

COLD = """Rep: What is your role there?
Prospect: I run revenue operations, so the dialer stack sits with me.
Rep: What's hurting today?
Prospect: Our reps lose hours to bad numbers and voicemails.
Rep: Who signs off on tools?
Prospect: I do, up to a point.
Rep: How big is the team?
Prospect: About twenty SDRs."""
DISCOVERY = """AE: Walk me through your role.
Prospect: I'm a RevOps analyst. I pull reports for the sales leader.
AE: What problem are you solving?
Prospect: Honestly, connect rates are fine. I was curious about reporting.
AE: Who would approve a purchase?
Prospect: Our VP of Sales, and she hasn't been looped in.
AE: Team size?
Prospect: Six SDRs, maybe seven."""

# criterion: (cold grade, cold quote, discovery grade, discovery quote)
GRADES = {
 "Title": ("PASS", "I run revenue operations", "FAIL", "I'm a RevOps analyst."),
 "Pain": ("PASS", "Our reps lose hours to bad numbers and voicemails.", "FAIL", "connect rates are fine"),
 "Path to Power": ("PARTIAL", "I do, up to a point.", "FAIL", "she hasn't been looped in"),
 "Company Fit": ("PASS", "About twenty SDRs.", "PARTIAL", "Six SDRs, maybe seven."),
}
