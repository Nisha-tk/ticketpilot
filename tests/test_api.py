# Whole-backend tests, role by role
from types import SimpleNamespace

import pytest
from conftest import PASSWORD

from ticketpilot.core.constants import Suggestion


# Creates a ticket and returns its data
def make_ticket(client, headers, title="VPN down", description="cannot connect to the office VPN today"):
    response = client.post("/tickets", headers=headers,
                           json={"title": title, "description": description})
    assert response.status_code == 201, response.text
    return response.json()["data"]


# Each role sees only what it should
def test_visibility(client, make_org, add_user):
    acme, other = make_org("Acme"), make_org("Other")
    agent = add_user(acme.admin, "agent@acme.com", "agent")
    second = add_user(acme.admin, "second@acme.com", "user")
    url = f"/tickets/{make_ticket(client, acme.user)['id']}"

    assert client.get(url, headers=acme.user).status_code == 200
    assert client.get(url, headers=acme.admin).status_code == 200
    assert client.get(url, headers=second).status_code == 404
    assert client.get(url, headers=agent).status_code == 404
    assert client.get(url, headers=other.admin).status_code == 404


# With no agent the ticket waits; a new agent receives it
def test_pool(client, make_org, add_user):
    acme = make_org("Acme")
    url = f"/tickets/{make_ticket(client, acme.user)['id']}"
    waiting = client.post(f"{url}/escalate", headers=acme.user).json()["data"]
    assert waiting["status"] == "escalated"

    agent = add_user(acme.admin, "agent@acme.com", "agent")
    assert client.get(url, headers=agent).json()["data"]["status"] == "in_progress"


# Tickets are shared between agents
def test_least_busy(client, make_org, add_user):
    acme = make_org("Acme")
    add_user(acme.admin, "one@acme.com", "agent")
    add_user(acme.admin, "two@acme.com", "agent")
    owners = set()
    for _ in range(2):
        ticket = make_ticket(client, acme.user)
        response = client.post(f"/tickets/{ticket['id']}/escalate", headers=acme.user)
        owners.add(response.json()["data"]["assigned_to_id"])
    assert len(owners) == 2


# A past fix is used; an unknown problem goes to support
def test_suggest(client, make_org):
    acme = make_org("Acme")
    old = make_ticket(client, acme.admin)
    client.patch(f"/tickets/{old['id']}/resolve", headers=acme.admin,
                 json={"resolution": "Updated the VPN client"})

    new = make_ticket(client, acme.user, "VPN drops", "my VPN disconnects every few minutes now")
    result = client.post(f"/tickets/{new['id']}/suggest", headers=acme.user).json()["data"]
    assert result["based_on"] == [old["id"]]

    odd = make_ticket(client, acme.user, "Screen", "my laptop screen cracked after it fell")
    client.post(f"/tickets/{odd['id']}/suggest", headers=acme.user)
    after = client.get(f"/tickets/{odd['id']}", headers=acme.user).json()["data"]
    assert after["status"] == "escalated"


# Similar tickets can reveal other people's tickets, so only an admin may ask
def test_similar_is_admin_only(client, make_org, add_user):
    acme = make_org("Acme")
    agent = add_user(acme.admin, "agent@acme.com", "agent")
    ticket = make_ticket(client, acme.user)
    # Assign it to the agent, so the refusal is about the role, not the ticket
    client.post(f"/tickets/{ticket['id']}/escalate", headers=acme.user)
    url = f"/tickets/{ticket['id']}/similar"

    assert client.get(url, headers=agent).status_code == 403
    assert client.get(url, headers=acme.admin).status_code == 200


# A finished ticket keeps its first fix
def test_resolve_only_once(client, make_org):
    acme = make_org("Acme")
    url = f"/tickets/{make_ticket(client, acme.user)['id']}"

    def resolve(text):
        return client.patch(f"{url}/resolve", headers=acme.admin, json={"resolution": text})

    assert resolve("First fix").status_code == 200
    assert resolve("Second fix").status_code == 409
    assert client.get(url, headers=acme.admin).json()["data"]["resolution"] == "First fix"


# An empty or slightly changed fallback reply still sends the ticket to support
@pytest.mark.parametrize("reply", [
    None,
    "   ",
    Suggestion.FALLBACK_MESSAGE.rstrip("."),
    f'"{Suggestion.FALLBACK_MESSAGE.upper()}"',
    Suggestion.FALLBACK_MESSAGE.replace(". ", ".\n"),
])
def test_suggest_tolerant_fallback(client, make_org, monkeypatch, reply):
    message = SimpleNamespace(content=reply)
    answer = SimpleNamespace(choices=[SimpleNamespace(message=message)])
    llm = SimpleNamespace(chat=SimpleNamespace(
        completions=SimpleNamespace(create=lambda **k: answer)))
    monkeypatch.setattr("ticketpilot.services.suggestion_service.OpenAI", lambda **k: llm)

    acme = make_org("Acme")
    old = make_ticket(client, acme.admin)
    client.patch(f"/tickets/{old['id']}/resolve", headers=acme.admin,
                 json={"resolution": "Updated the VPN client"})
    url = f"/tickets/{make_ticket(client, acme.user)['id']}"

    response = client.post(f"{url}/suggest", headers=acme.user)
    assert response.status_code == 200, response.text
    assert response.json()["data"]["suggestion"] == Suggestion.FALLBACK_MESSAGE
    assert client.get(url, headers=acme.user).json()["data"]["status"] == "escalated"


# Upload rules per role
def test_upload(client, make_org, add_user):
    acme = make_org("Acme")
    agent = add_user(acme.admin, "agent@acme.com", "agent")
    ticket = make_ticket(client, acme.user)
    client.post(f"/tickets/{ticket['id']}/escalate", headers=acme.user)
    good = {"file": ("vpn.txt", b"Restart the VPN")}

    def upload(headers, files=good, **params):
        return client.post("/documents", headers=headers, files=files, params=params).status_code

    assert upload(acme.admin) == 202
    assert upload(agent) == 400
    assert upload(agent, ticket_id=ticket["id"]) == 202
    assert upload(acme.user) == 403
    assert upload(acme.admin, files={"file": ("photo.png", b"x")}) == 400


# A file uploaded for one ticket is used for that ticket only; general files for all
def test_suggest_keeps_ticket_files_private(client, make_org, add_user):
    acme = make_org("Acme")
    second = add_user(acme.admin, "second@acme.com", "user")
    mine = make_ticket(client, acme.user)
    theirs = make_ticket(client, second)

    def upload(name, **params):
        files = {"file": (name, b"Restart the VPN")}
        response = client.post("/documents", headers=acme.admin, files=files, params=params)
        assert response.status_code == 202, response.text

    def sources(headers, ticket):
        response = client.post(f"/tickets/{ticket['id']}/suggest", headers=headers)
        return response.json()["data"]["based_on"]

    upload("private.txt", ticket_id=mine["id"])
    assert len(sources(acme.user, mine)) == 1
    assert sources(second, theirs) == []

    upload("general.txt")
    assert len(sources(acme.user, mine)) == 2
    assert len(sources(second, theirs)) == 1


# Role limits and tenant deactivation
def test_permissions(client, superadmin, make_org):
    acme = make_org("Acme")
    body = {"email": "x@acme.com", "first_name": "X", "password": PASSWORD, "role": "superadmin"}
    assert client.post("/users", json=body, headers=acme.admin).status_code == 403
    assert client.post("/tenants", json={"name": "New"}, headers=acme.admin).status_code == 403
    assert client.get("/tickets", headers=superadmin).status_code == 403

    client.delete(f"/tenants/{acme.id}", headers=superadmin)
    assert client.get("/tickets", headers=acme.admin).status_code == 403


# Logout and password change end old tokens
def test_auth(client, make_org, login):
    acme = make_org("Acme")
    assert client.post("/auth/logout", headers=acme.user).status_code == 200
    assert client.get("/auth/me", headers=acme.user).status_code == 401

    body = {"current_password": PASSWORD, "new_password": "new-password-456"}
    assert client.post("/auth/change-password", json=body, headers=acme.admin).status_code == 200
    assert client.get("/auth/me", headers=acme.admin).status_code == 401
    assert client.get("/auth/me", headers=login("admin@acme.com", "new-password-456")).status_code == 200

# An admin lists only their own org's people
def test_list_users(client, make_org):
    acme, _ = make_org("Acme"), make_org("Other")
    people = client.get("/users", headers=acme.admin).json()["data"]
    assert {p["email"] for p in people} == {"admin@acme.com", "user@acme.com"}
    assert client.get("/users", headers=acme.user).status_code == 403