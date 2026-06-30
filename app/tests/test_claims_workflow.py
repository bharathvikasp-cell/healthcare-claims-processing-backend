from datetime import date
from app.models.provider import Provider
from app.models.member import Member

def ids(db):
    return db.query(Provider).first().id, db.query(Member).filter_by(coverage_active=True).first().id

def test_health_ready_metrics(client):
    assert client.get("/api/v1/health").status_code == 200
    assert client.get("/api/v1/ready").status_code == 200
    assert client.get("/metrics").status_code == 200
    assert client.get("/openapi.json").json()["info"]["title"] == "Healthcare Claims Processing Backend"

def test_auth_and_rbac(client, auth):
    res = client.get("/api/v1/providers", headers=auth)
    assert res.status_code == 200
    no_auth = client.get("/api/v1/providers")
    assert no_auth.status_code == 401

def test_provider_member_listing(client, auth):
    assert client.get("/api/v1/providers?network_status=in_network", headers=auth).json()["total"] >= 1
    assert client.get("/api/v1/members?coverage_active=true", headers=auth).json()["total"] >= 1

def test_claim_intake_adjudication_payment(client, auth, db):
    provider_id, member_id = ids(db)
    payload = {"provider_id": provider_id, "member_id": member_id, "service_date": str(date.today()), "diagnosis_code": "M54.50", "procedure_code": "97110", "billed_amount": "500.00", "lines": [{"line_number":1,"procedure_code":"97110","units":2,"charge_amount":"500.00"}]}
    created = client.post("/api/v1/claims", json=payload, headers=auth)
    assert created.status_code == 201, created.text
    claim = created.json()
    assert claim["status"] == "received"
    adjudicated = client.post(f"/api/v1/claims/{claim['id']}/adjudicate", headers=auth)
    assert adjudicated.status_code == 200
    assert adjudicated.json()["status"] == "approved"
    paid = client.post(f"/api/v1/claims/{claim['id']}/payments", headers=auth)
    assert paid.status_code == 201
    assert paid.json()["payment_reference"].startswith("PAY-")

def test_prior_auth_denial_exception_and_appeal(client, auth, db):
    provider_id, member_id = ids(db)
    payload = {"provider_id": provider_id, "member_id": member_id, "service_date": str(date.today()), "diagnosis_code": "M25.561", "procedure_code": "27447", "billed_amount": "12000.00", "lines": []}
    created = client.post("/api/v1/claims", json=payload, headers=auth).json()
    assert created["status"] == "denied"
    exceptions = client.get("/api/v1/claims/exceptions", headers=auth).json()
    assert exceptions["total"] >= 1
    appeal = client.post(f"/api/v1/claims/{created['id']}/appeals", json={"submitted_by":"Provider", "reason":"Authorization attached after intake."}, headers=auth)
    assert appeal.status_code == 201

def test_search_audit_summary(client, auth, db):
    provider_id, member_id = ids(db)
    payload = {"provider_id": provider_id, "member_id": member_id, "service_date": str(date.today()), "diagnosis_code": "E11.9", "procedure_code": "99213", "billed_amount": "200.00"}
    claim = client.post("/api/v1/claims", json=payload, headers=auth).json()
    assert client.get("/api/v1/claims/search?q=99213", headers=auth).status_code == 200
    assert client.get("/api/v1/claims/summary", headers=auth).status_code == 200
    admin = client.post("/api/v1/auth/login", json={"email":"admin@claims.demo","password":"StrongPass123!"}).json()["access_token"]
    admin_auth = {"Authorization": f"Bearer {admin}"}
    audits = client.get("/api/v1/claims/audit-logs?entity_type=claim", headers=admin_auth)
    assert audits.status_code == 200
    assert audits.json()["total"] >= 1

def test_create_provider_member_and_user(client):
    admin = client.post("/api/v1/auth/login", json={"email":"admin@claims.demo","password":"StrongPass123!"}).json()["access_token"]
    headers = {"Authorization": f"Bearer {admin}"}
    user = client.post("/api/v1/auth/users", json={"email":"viewer2@claims.demo","full_name":"Viewer Two","password":"StrongPass123!","role":"viewer"}, headers=headers)
    assert user.status_code == 201
    provider = client.post("/api/v1/providers", json={"npi":"1112223334","name":"Demo Lab","specialty":"Laboratory","network_status":"out_of_network","tax_id":"75-0000001"}, headers=headers)
    assert provider.status_code == 201
    member = client.post("/api/v1/members", json={"member_number":"MBR-20001","first_name":"Taylor","last_name":"Kim","date_of_birth":"1990-01-01","plan_code":"PPO-GOLD","coverage_active":True}, headers=headers)
    assert member.status_code == 201
