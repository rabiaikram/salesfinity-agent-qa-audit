"""Six mocked contract simulations. No network. Each returns naive vs guarded outcomes."""
import re, sqlite3, hashlib, json
from typing import Literal
from urllib.parse import urlparse
import phonenumbers
from pydantic import BaseModel, ConfigDict, Field, ValidationError, field_validator
from synthetic_data import *

OID = re.compile(r"^[0-9a-f]{24}$")
UNSAFE = re.compile(r"<[a-zA-Z/!][^>]*>|\{\{.*?\}\}", re.S)

def ledger():
    db = sqlite3.connect(":memory:")
    db.execute("CREATE TABLE seen(k TEXT PRIMARY KEY)")
    return db

def first_time(db, key):
    return db.execute("INSERT OR IGNORE INTO seen VALUES(?)", (key,)).rowcount == 1

def e164(raw):
    """NANP normalizer. is_possible (not is_valid) so 555-01xx fixtures pass."""
    n = phonenumbers.parse(raw, "US")
    if not phonenumbers.is_possible_number(n):
        raise ValueError("impossible phone number")
    return phonenumbers.format_number(n, phonenumbers.PhoneNumberFormat.E164)

def _parse(url):
    url = url.strip()
    return urlparse(url if "://" in url else "//" + url)

def domain(url):
    """Bare hostname: no scheme, www, port, path, query or fragment."""
    return (_parse(url).hostname or "").removeprefix("www.")

def linkedin_key(url):
    return domain(url) + _parse(url).path.rstrip("/").lower()

class Phone(BaseModel):
    model_config = ConfigDict(extra="forbid")
    type: Literal["mobile", "direct", "office"]
    number: str
    country_code: str = Field(pattern=r"^[A-Z]{2}$")  # stricter than API: required here
    extension: str | None = None
    @field_validator("number")
    @classmethod
    def normalize(cls, v): return e164(v)

class Contact(BaseModel):
    model_config = ConfigDict(extra="forbid")
    first_name: str
    last_name: str
    email: str
    company: str
    website: str
    phone_numbers: list[Phone] = Field(max_length=10)
    @field_validator("website")
    @classmethod
    def site(cls, v):
        if not domain(v):
            raise ValueError("website has no hostname")
        return "https://" + domain(v)

def out(ok, metric, before, after, payload):
    return dict(passed=ok, metric=metric, before=before, after=after, payload=payload)

def timeout_retry(guard):
    lists, tasks, db = [], [], ledger()
    name, ids = "Q1 Ops Leaders", ["c" * 24, "c" * 24]
    op = hashlib.sha256(json.dumps([name, ids]).encode()).hexdigest()
    for attempt in (1, 2):  # attempt 1 commits, then the gateway returns 504
        if not guard:
            lists.append(name)
        elif first_time(db, op) and name not in lists:  # ledger + search pre-check
            lists.append(name)
    for i, cid in enumerate(ids):
        if not guard or first_time(db, "task:" + cid):
            tasks.append(cid)
    n, t = len(lists), len(tasks)
    return out(n == 1 and t == 1, "Lists / tasks created", "2 / 2", f"{n} / {t}",
        {"POST /v1/contact-lists": {"name": name, "result": "504 after commit, then retried"},
         "pre_check": "GET /v1/contact-lists/csv?search=Q1%20Ops%20Leaders",
         "POST /v2/sequencer/tasks/bulk": {"Idempotency-Key": op[:16] if guard else "new on each call", "contact_ids": ids}})

def merge_queue(guard):
    rows = LIST_A + LIST_B
    dialed_count, delete_sources = 7, False if guard else True
    if guard:
        db = ledger()
        rows = [r for r in rows if first_time(db, r["email"].strip().lower() + "|" + e164(r["phone"]))]
    reimport = not (guard and dialed_count > 0)
    ok = len(rows) == 3 and not reimport and not delete_sources
    return out(ok, "Merged rows / queue reset", "4 / yes", f"{len(rows)} / {'yes' if reimport else 'no'}",
        {"merge_contact_lists": {"delete_sources": delete_sources},
         "add_contact_to_list": {"tag": "required" if guard else None},
         "dialed_count": dialed_count, "reimport_contacts": "called" if reimport else "BLOCKED"})

def dirty_data(guard):
    sent, notes = dict(DIRTY_CONTACT), 0
    contact_exists = False  # list_notes returns 404
    try:
        Contact(**sent); rejected = False
    except ValidationError:
        rejected = True
    if guard:
        sent["phone_numbers"] = [{"type": "direct", "number": sent.pop("phone"), "country_code": "US"}]
        sent = Contact(**sent).model_dump(exclude_none=True)
    if not guard or contact_exists:
        notes += 1
    ok = rejected and "phone_numbers" in sent and notes == 0
    return out(ok, "400s / orphan notes", "1 / 1", "0 / 0" if ok else "1 / 1",
        {"POST /v1/contact-lists": {"name": "Synthetic demo list", "user_id": USER_ID, "contacts": [sent]},
         "status": 201 if guard else "400: contacts.0.property phone should not exist",
         "list_notes": 404, "create_note": "blocked" if guard else "created minimal orphan record"})

ID_FILTERS = {"filters[user_ids][]", "filters[contact_ids]", "filters[contact_list_ids]"}

def check_query(q):
    """Fail closed: unknown keys and non-24-hex IDs are errors, never dropped."""
    errors = [f"unknown param: {k}" for k in q if k not in ALLOWED_LOG_KEYS]
    errors += [f"not a 24-hex ID in {k}: {q[k]}" for k in ID_FILTERS & q.keys() if not OID.match(str(q[k]))]
    return errors

def log_filter(guard):
    dirty = {"filters[user_ids][]": "usr_123", "rep": "maya"}
    req, errors, alert = dirty, [], None
    if guard:
        errors = check_query(dirty)  # block the dirty request, then rebuild from GET /v1/team
        req = {"filters[user_ids][]": ACTIVE_USERS[0], "page": 1, "limit": 100}
        assert not check_query(req)
        alert = "403 = auth failure: stop, do not retry (API never sends 401)"
    uid = req["filters[user_ids][]"]
    rows = [c for c in CALLS if not OID.match(uid) or c["user_id"] == uid]
    return out(len(rows) == 12 and alert is not None, "Matching call rows", "240", str(len(rows)),
        {"dirty_request": dirty, "blocked_because": errors, "GET /v1/call-log sent": req,
         "rows_matched": len(rows), "auth_handler": alert or "waits for 401, misses 403"})

def credits_email(guard):
    balance, cache = 0, {"linkedin.example/in/maya-chen": {"status": "cached"}}
    url = "https://www.LinkedIn.example/in/Maya-Chen/?utm=x"
    body = "<p>Hi {{first_name}}, quick question.</p>"
    calls_402, stalled = 0, 0
    if guard:
        key = linkedin_key(url)
        if key not in cache and balance > 0:
            balance -= 1
        blocked = bool(UNSAFE.search(body))
    else:
        calls_402, blocked = 1, False
    if not blocked:
        stalled = 1
    return out(not calls_402 and not stalled, "402 errors / stalled tasks", "1 / 1", f"{calls_402} / {stalled}",
        {"separate_pools (illustrative labels)": {"smart_enrich_dialer_credits": 500, "api_enrichment_credits": balance},
         "get_enrichment_credits reads": "api_enrichment_credits only", "linkedin_url": url,
         "manual_email.body": body, "send": "BLOCKED before API" if blocked else "queued, stuck pending"})

def webhooks(guard):
    events = [{"x-salesfinity-event-id": "evt_demo_001", "attempt": i} for i in (1, 2, 3)]
    db = ledger()
    done = sum(1 for e in events if not guard or first_time(db, e["x-salesfinity-event-id"]))
    audit = ["Callback Requested"] if guard else []
    return out(done == 1 and bool(audit), "Times call processed", "3", str(done),
        {"deliveries": events, "x-salesfinity-signature": "UNVERIFIABLE: no dashboard secret yet",
         "unticked_dispositions (no CALL_LOGGED)": audit,
         "warning": "Dedupe is NOT authentication. Treat payloads as untrusted." if guard else None})

CHECKS = [
 (timeout_retry, "Timeout and duplicate retry", "A slow response can double your lists and tasks. Reps then work the same buyer twice.",
  "SQLite write ledger, search before retry, batch contact-ID dedupe. 60s timeout and 55s gateway 504 count as unknown outcomes."),
 (merge_queue, "Merge duplicates and stale dialing queue", "Buyers get dialed twice, or a half-finished list starts over.",
  "Dedupe on email + E.164, require a tag, block reimport when dialed_count > 0, default delete_sources=false. remove_contact_from_list already removes immediately."),
 (dirty_data, "Dirty phone and phantom note", "Bad fields fail imports, and notes can land on records that are not real contacts.",
  "Strict Pydantic model (extra=forbid), E.164 and domain normalizers, list_notes check before create_note."),
 (log_filter, "Silent call-log filter drop and 403 auth", "A report about one rep can quietly describe the whole team.",
  "Bracketed filters[...] whitelist, 24-hex check, user resolved from GET /v1/team, fail fast on 403."),
 (credits_email, "Enrichment credits and plain-text email", "Agents hit a wall on empty API credits, and emails sit in pending.",
  "Normalized LinkedIn URL cache, balance pre-flight, HTML and {{...}} blocker. API credits are separate from dialer SmartEnrich."),
 (webhooks, "Webhook verification gap", "One call can be logged three times, and the sender cannot yet be verified.",
  "SQLite event-ID dedupe (up to 3 attempts), unticked disposition audit, explicit security warning."),
]

def slack_payload(decision="PENDING", reason=""):
    lines = "\n".join(f"*{k}*: cold {c} (“{cq}”) | discovery {d} (“{dq}”)" for k, (c, cq, d, dq) in GRADES.items())
    button = lambda t, s: {"type": "button", "text": {"type": "plain_text", "text": t}, "style": s, "action_id": t.lower()}
    return {"simulated": True, "review": {"decision": decision, "reason": reason}, "blocks": [
        {"type": "header", "text": {"type": "plain_text", "text": "NEEDS REVIEW — DISPUTE ELIGIBLE"}},
        {"type": "section", "text": {"type": "mrkdwn", "text": lines}},
        {"type": "actions", "elements": [button("Approve", "primary"), button("Dispute", "danger")]}]}
