# Creates a ticket through the API
def make_ticket(client, tenant_id, title, description, external_id):
    body = {"tenant_id": tenant_id, "title": title,
            "description": description, "external_id": external_id}
    return client.post("/tickets", json=body)


# Create works, and a repeated external_id is rejected
def test_create_and_duplicate(client, tenant_id):
    assert make_ticket(client, tenant_id, "VPN down", "cannot connect", "A1").status_code == 201
    assert make_ticket(client, tenant_id, "VPN down", "cannot connect", "A1").status_code == 409


# One tenant cannot read another's ticket
def test_tenant_isolation(client, tenant_id):
    ticket = make_ticket(client, tenant_id, "VPN down", "cannot connect", "A1").json()
    other = client.post("/tenants", json={"name": "Other"}).json()["id"]
    response = client.get(f"/tickets/{ticket['id']}", params={"tenant_id": other})
    assert response.status_code == 404


# A short description asks for more details
def test_vague_ticket(client, tenant_id):
    ticket = make_ticket(client, tenant_id, "Help", "not working", "A1").json()
    response = client.post(f"/tickets/{ticket['id']}/suggest", params={"tenant_id": tenant_id})
    assert "more details" in response.json()["suggestion"]


# A resolved match is used; an unrelated ticket goes to a person
def test_suggest(client, tenant_id):
    params = {"tenant_id": tenant_id}
    old = make_ticket(client, tenant_id, "VPN down", "cannot connect to the office VPN today", "A1").json()
    client.patch(f"/tickets/{old['id']}/resolve", params=params, json={"resolution": "Updated client"})

    new = make_ticket(client, tenant_id, "VPN drops", "my VPN disconnects every few minutes now", "A2").json()
    result = client.post(f"/tickets/{new['id']}/suggest", params=params).json()
    assert result["based_on"] == [old["id"]]

    odd = make_ticket(client, tenant_id, "Screen", "my laptop screen cracked after it fell", "A3").json()
    result = client.post(f"/tickets/{odd['id']}/suggest", params=params).json()
    assert result["based_on"] == []


# Text files upload; images are rejected
def test_document_upload(client, tenant_id):
    params = {"tenant_id": tenant_id}
    good = client.post("/documents", params=params, files={"file": ("vpn.txt", b"Restart the VPN")})
    bad = client.post("/documents", params=params, files={"file": ("photo.png", b"x")})
    assert good.status_code == 202
    assert bad.status_code == 400