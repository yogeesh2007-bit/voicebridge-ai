import sys, os
sys.path.insert(0, os.path.join(os.path.dirname(__file__), '..', 'backend'))
from fastapi.testclient import TestClient
from main import app

client = TestClient(app)

def test_health():
    r = client.get("/api/health")
    assert r.status_code == 200
    assert r.json()["status"] == "ok"

def test_capabilities():
    r = client.get("/api/capabilities")
    assert r.status_code == 200
    assert r.json()["key_free_startup"] is True

def test_session_create():
    r = client.post("/api/session/create", json={})
    assert r.status_code == 200
    assert "session_id" in r.json()

def test_flagship_flow():
    s = client.post("/api/session/create", json={}).json()
    sid = s["session_id"]
    # upload not needed; samples seeded
    # create task via intent parse
    tr = client.post("/api/intent/parse", json={"session_id": sid, "transcript": "Help me apply for an internship at Zoho using my latest resume", "language": "en"})
    assert tr.status_code == 200
    d = tr.json()
    assert d["intent"] == "document_to_email"
    assert d["entities"].get("company") == "Zoho"
    # create task
    tc = client.post("/api/task/create", json={"session_id": sid, "intent": d["intent"], "entities": d["entities"], "outcome_text": "apply zoho"}).json()
    tid = tc["task_id"]
    # documents
    docs = client.get(f"/api/task/{tid}/documents").json()
    assert len(docs["candidates"]) >= 1
    # run (may need selection)
    run = client.post(f"/api/task/{tid}/run", json={}).json()
    if run.get("needs_selection"):
        # select first
        client.post(f"/api/task/{tid}/select-document", params={"filename": docs["candidates"][0]["name"]})
        run = client.post(f"/api/task/{tid}/run", json={}).json()
    assert run.get("status") == "completed", run
    # artifacts
    arts = client.get(f"/api/task/{tid}/artifacts").json()["artifacts"]
    names = [a["name"] for a in arts]
    assert any(n.endswith(".pdf") for n in names)
    assert any(n.endswith(".eml") for n in names)
    # receipt
    rec = client.get(f"/api/task/{tid}/receipt").json()
    assert rec["email_sent"] is False
    # download pdf
    pdf_name = [n for n in names if n.endswith(".pdf")][0]
    dl = client.get(f"/api/artifact/{sid}/outputs/{pdf_name}")
    assert dl.status_code == 200
    assert dl.content[:4] == b"%PDF"

def test_correction_zoho_to_tcs():
    s = client.post("/api/session/create", json={}).json()
    sid = s["session_id"]
    tr = client.post("/api/intent/parse", json={"session_id": sid, "transcript": "resume pdf email to TCS", "language": "en"}).json()
    tc = client.post("/api/task/create", json={"session_id": sid, "intent": tr["intent"], "entities": tr["entities"]}).json()
    tid = tc["task_id"]
    docs = client.get(f"/api/task/{tid}/documents").json()
    client.post(f"/api/task/{tid}/select-document", params={"filename": docs["candidates"][0]["name"]})
    client.post(f"/api/task/{tid}/run", json={})
    # verify email contains TCS not Zoho
    arts = client.get(f"/api/task/{tid}/artifacts").json()["artifacts"]
    eml = [a["name"] for a in arts if a["name"].endswith(".eml")][0]
    content = client.get(f"/api/artifact/{sid}/outputs/{eml}").content.decode()
    assert "TCS" in content
    assert "Zoho" not in content

def test_reset_session():
    s = client.post("/api/session/create", json={}).json()
    sid = s["session_id"]
    r = client.post(f"/api/reset-session-data/{sid}")
    assert r.status_code == 200
    assert r.json()["status"] == "reset"
