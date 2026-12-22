import sys, pathlib
sys.path.insert(0, str(pathlib.Path(__file__).resolve().parents[1]))
import pytest
from pydantic import ValidationError
import guardrails as g
from synthetic_data import DIRTY_CONTACT, COLD, DISCOVERY, GRADES

def both(f):
    assert not f(False)["passed"]
    r = f(True); assert r["passed"]; return r

def test_timeout_retry(): assert both(g.timeout_retry)["after"] == "1 / 1"
def test_merge_queue(): assert both(g.merge_queue)["payload"]["reimport_contacts"] == "BLOCKED"
def test_dirty_data():
    with pytest.raises(ValidationError): g.Contact(**DIRTY_CONTACT)
    c = both(g.dirty_data)["payload"]["POST /v1/contact-lists"]["contacts"][0]
    assert c["phone_numbers"] == [{"type": "direct", "number": "+12125550142", "country_code": "US"}]
    assert {"first_name", "last_name", "company", "website"} <= c.keys()
    with pytest.raises(ValidationError): g.Phone(type="home", number="+12125550142", country_code="US")
def test_log_filter():
    r = both(g.log_filter)
    assert r["after"] == "12" and len(r["payload"]["blocked_because"]) == 2
def test_credits_email():
    assert g.UNSAFE.search("<b>x</b>") and g.UNSAFE.search("{{name}}") and not g.UNSAFE.search("2 < 3")
    both(g.credits_email)
    assert g.domain("https://www.Salesfinity.ai/pricing?utm=x#top") == "salesfinity.ai"
    assert g.domain("salesfinity.ai?x=1") == "salesfinity.ai"
    assert g.linkedin_key("https://www.linkedin.com/in/Jane-Doe/?trk=a#b") == "linkedin.com/in/jane-doe"
def test_webhooks(): assert both(g.webhooks)["after"] == "1"
def test_transcript_quotes_are_verbatim():
    for _, cq, _, dq in GRADES.values():
        assert cq in COLD and dq in DISCOVERY
    assert g.slack_payload("DISPUTED", "x")["review"]["decision"] == "DISPUTED"
