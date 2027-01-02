# Whole-backend tests, role by role
from types import SimpleNamespace
from uuid import UUID

import pytest
from conftest import PASSWORD, TestSession

from ticketpilot.core.constants import Suggestion, TicketStatus
from ticketpilot.models import Ticket


# Creates a ticket and returns its data
def make_ticket(client, headers, title="VPN down", description="cannot connect to the office VPN today"):
    response = client.post("/tickets", headers=headers,
                           json={"title": title, "description": description})
    assert response.status_code == 201, response.text
    return response.json()["data"]


# The logged-in person's id
def user_id(client, headers) -> str:
    return client.get("/auth/me", headers=headers).json()["data"]["id"]


# Makes a person the creator of a ticket directly in the database
def set_creator(client, ticket, headers):
    with TestSession() as db:
        db.get(Ticket, UUID(ticket["id"])).created_by_id = UUID(user_id(client, headers))
        db.commit()


# Gives a ticket a past fix directly, for tests that only need history
def set_resolved(ticket, resolution):
    with TestSession() as db:
        row = db.get(Ticket, UUID(ticket["id"]))
        row.status, row.resolution = TicketStatus.RESOLVED, resolution
        db.commit()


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
    set_resolved(old, "Updated the VPN client")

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
def test_resolve_only_once(client, make_org, add_user):
    acme = make_org("Acme")
    agent = add_user(acme.admin, "agent@acme.com", "agent")
    url = f"/tickets/{make_ticket(client, acme.user)['id']}"
    client.post(f"{url}/escalate", headers=acme.user)

    def resolve(text):
        return client.patch(f"{url}/resolve", headers=agent, json={"resolution": text})

    assert resolve("First fix").status_code == 200
    assert resolve("Second fix").status_code == 409
    assert client.get(url, headers=acme.admin).json()["data"]["resolution"] == "First fix"


# An admin manages tickets but cannot resolve them
def test_admin_cannot_resolve(client, make_org, add_user):
    acme = make_org("Acme")
    add_user(acme.admin, "agent@acme.com", "agent")
    url = f"/tickets/{make_ticket(client, acme.user)['id']}"
    client.post(f"{url}/escalate", headers=acme.user)

    response = client.patch(f"{url}/resolve", headers=acme.admin, json={"resolution": "Done"})
    assert response.status_code == 403
    ticket = client.get(url, headers=acme.admin).json()["data"]
    assert ticket["status"] == "in_progress"
    assert ticket["resolution"] is None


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
    set_resolved(old, "Updated the VPN client")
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


# The creator is skipped by auto-assignment, even when least busy
def test_creator_is_never_auto_assigned(client, make_org, add_user):
    acme = make_org("Acme")
    creator = add_user(acme.admin, "creator@acme.com", "agent")
    other = add_user(acme.admin, "other@acme.com", "agent")
    # Give the other agent one ticket, so the creator is the least busy
    first = make_ticket(client, acme.user)
    client.post(f"/tickets/{first['id']}/escalate", headers=acme.admin)
    client.patch(f"/tickets/{first['id']}/assign", headers=acme.admin,
                 json={"agent_id": user_id(client, other)})

    own = make_ticket(client, acme.user)
    set_creator(client, own, creator)
    response = client.post(f"/tickets/{own['id']}/escalate", headers=acme.admin)
    assert response.json()["data"]["assigned_to_id"] == user_id(client, other)


# With only the creator as agent the ticket waits for another one
def test_own_ticket_waits_for_another_agent(client, make_org, add_user):
    acme = make_org("Acme")
    creator = add_user(acme.admin, "creator@acme.com", "agent")
    ticket = make_ticket(client, acme.user)
    set_creator(client, ticket, creator)
    url = f"/tickets/{ticket['id']}"

    waiting = client.post(f"{url}/escalate", headers=acme.admin).json()["data"]
    assert waiting["status"] == "escalated"
    assert waiting["assigned_to_id"] is None

    other = add_user(acme.admin, "other@acme.com", "agent")
    taken = client.get(url, headers=acme.admin).json()["data"]
    assert taken["assigned_to_id"] == user_id(client, other)


# An admin cannot give a ticket to the agent who raised it
def test_reassign_refuses_creator(client, make_org, add_user):
    acme = make_org("Acme")
    creator = add_user(acme.admin, "creator@acme.com", "agent")
    ticket = make_ticket(client, acme.user)
    set_creator(client, ticket, creator)

    response = client.patch(f"/tickets/{ticket['id']}/assign", headers=acme.admin,
                            json={"agent_id": user_id(client, creator)})
    assert response.status_code == 400


# An agent sees tickets they raised or are assigned to, and no others
def test_agent_sees_own_and_assigned(client, make_org, add_user):
    acme = make_org("Acme")
    agent = add_user(acme.admin, "agent@acme.com", "agent")
    assigned, own, other = (make_ticket(client, acme.user) for _ in range(3))
    client.post(f"/tickets/{assigned['id']}/escalate", headers=acme.user)
    set_creator(client, own, agent)

    page = client.get("/tickets", headers=agent).json()["data"]
    assert {t["id"] for t in page["items"]} == {assigned["id"], own["id"]}
    stats = client.get("/tickets/stats", headers=agent).json()["data"]
    assert sum(row["count"] for row in stats) == 2
    assert client.get(f"/tickets/{own['id']}", headers=agent).status_code == 200
    assert client.get(f"/tickets/{other['id']}", headers=agent).status_code == 404


# On a ticket they raised, an agent cannot resolve or upload; the assigned agent can
def test_creator_agent_cannot_handle_own_ticket(client, make_org, add_user):
    acme = make_org("Acme")
    creator = add_user(acme.admin, "creator@acme.com", "agent")
    ticket = make_ticket(client, acme.user)
    set_creator(client, ticket, creator)
    other = add_user(acme.admin, "other@acme.com", "agent")
    client.post(f"/tickets/{ticket['id']}/escalate", headers=acme.admin)

    def resolve(headers):
        return client.patch(f"/tickets/{ticket['id']}/resolve", headers=headers,
                            json={"resolution": "Restarted the VPN"}).status_code

    def upload(headers):
        files = {"file": ("vpn.txt", b"Restart the VPN")}
        return client.post("/documents", headers=headers, files=files,
                           params={"ticket_id": ticket["id"]}).status_code

    assert upload(creator) == 403
    assert resolve(creator) == 403
    assert upload(other) == 202
    assert resolve(other) == 200


# An agent raises a ticket and sends it to support: someone else gets it
def test_agent_raises_and_escalates(client, make_org, add_user):
    acme, rival = make_org("Acme"), make_org("Other")
    agent = add_user(acme.admin, "agent@acme.com", "agent")
    other = add_user(acme.admin, "other@acme.com", "agent")
    outsider = add_user(rival.admin, "agent@other.com", "agent")

    ticket = make_ticket(client, agent)
    url = f"/tickets/{ticket['id']}"
    assert client.get(url, headers=outsider).status_code == 404
    assert client.post(f"{url}/escalate", headers=outsider).status_code == 404

    sent = client.post(f"{url}/escalate", headers=agent).json()["data"]
    assert sent["assigned_to_id"] == user_id(client, other)


# "Ask AI" with no answer also sends an agent's own ticket to another agent
def test_agent_own_ticket_escalates_from_suggest(client, make_org, add_user):
    acme = make_org("Acme")
    agent = add_user(acme.admin, "agent@acme.com", "agent")
    other = add_user(acme.admin, "other@acme.com", "agent")
    url = f"/tickets/{make_ticket(client, agent)['id']}"

    assert client.post(f"{url}/suggest", headers=agent).status_code == 200
    after = client.get(url, headers=agent).json()["data"]
    assert after["assigned_to_id"] == user_id(client, other)


# "mine" narrows list and stats to the caller's own tickets, inside their organisation
def test_mine_filter(client, make_org):
    acme, rival = make_org("Acme"), make_org("Other")
    own = make_ticket(client, acme.admin)
    make_ticket(client, acme.user)
    make_ticket(client, rival.admin)

    def listed(**params):
        page = client.get("/tickets", headers=acme.admin, params=params).json()["data"]
        return page["total"], {t["id"] for t in page["items"]}

    assert listed()[0] == 2
    assert listed(mine=True) == (1, {own["id"]})
    stats = client.get("/tickets/stats", headers=acme.admin, params={"mine": True}).json()["data"]
    assert sum(row["count"] for row in stats) == 1

# Makes the fake AI reply with this text
def set_reply(monkeypatch, content):
    reply = SimpleNamespace(choices=[SimpleNamespace(message=SimpleNamespace(content=content))])
    llm = SimpleNamespace(chat=SimpleNamespace(
        completions=SimpleNamespace(create=lambda **k: reply)))
    monkeypatch.setattr("ticketpilot.services.suggestion_service.OpenAI", lambda **k: llm)


# Uploads a VPN document, general unless a ticket is given
def upload_vpn_note(client, admin, name, **params):
    files = {"file": (name, b"Restart the VPN")}
    assert client.post("/documents", headers=admin, files=files, params=params).status_code == 202


# Every kind of raiser can confirm from every unfinished status
@pytest.mark.parametrize("role", ["user", "agent", "admin"])
@pytest.mark.parametrize("status", ["open", "escalated", "in_progress"])
def test_raiser_confirms_fix(client, make_org, add_user, role, status):
    acme = make_org("Acme")
    raiser = {"user": acme.user, "admin": acme.admin}.get(role)
    if role == "agent":
        raiser = add_user(acme.admin, "raiser@acme.com", "agent")
    # With another agent an escalated ticket is assigned; without one it waits
    if status == "in_progress":
        add_user(acme.admin, "agent@acme.com", "agent")
    upload_vpn_note(client, acme.admin, "general.txt")
    url = f"/tickets/{make_ticket(client, raiser)['id']}"
    if status != "open":
        client.post(f"{url}/escalate", headers=raiser)
    assert client.get(url, headers=raiser).json()["data"]["status"] == status

    asked = client.post(f"{url}/suggest", headers=raiser).json()["data"]
    assert asked["can_confirm"] is True
    # Any text sent by the browser is ignored
    done = client.post(f"{url}/confirm-fix", headers=raiser, json={"resolution": "Hacked"})
    assert done.status_code == 200, done.text
    assert done.json()["data"]["status"] == "resolved"
    assert done.json()["data"]["resolution"] == "fake fix"
    assert client.post(f"{url}/confirm-fix", headers=raiser).status_code == 409


# Only the raiser confirms, and only what the raiser saw
def test_only_raiser_confirms(client, make_org, add_user, monkeypatch):
    acme, rival = make_org("Acme"), make_org("Other")
    agent = add_user(acme.admin, "agent@acme.com", "agent")
    second = add_user(acme.admin, "second@acme.com", "user")
    upload_vpn_note(client, acme.admin, "general.txt")
    url = f"/tickets/{make_ticket(client, acme.user)['id']}"
    client.post(f"{url}/escalate", headers=acme.user)
    client.post(f"{url}/suggest", headers=acme.user)

    set_reply(monkeypatch, "Something else")
    for other in (acme.admin, agent):
        asked = client.post(f"{url}/suggest", headers=other).json()["data"]
        assert asked["can_confirm"] is False
        assert client.post(f"{url}/confirm-fix", headers=other).status_code == 403
    for stranger in (second, rival.user, rival.admin):
        assert client.post(f"{url}/confirm-fix", headers=stranger).status_code == 404

    done = client.post(f"{url}/confirm-fix", headers=acme.user).json()["data"]
    assert done["resolution"] == "fake fix"
    assert "ai_answer" not in done


# "No fix" and "more details" replies clear the saved answer
@pytest.mark.parametrize("reply", [Suggestion.FALLBACK_MESSAGE, Suggestion.MORE_INFO_MESSAGE])
def test_nothing_to_confirm(client, make_org, monkeypatch, reply):
    acme = make_org("Acme")
    upload_vpn_note(client, acme.admin, "general.txt")
    url = f"/tickets/{make_ticket(client, acme.user)['id']}"
    assert client.post(f"{url}/confirm-fix", headers=acme.user).status_code == 409

    client.post(f"{url}/suggest", headers=acme.user)
    set_reply(monkeypatch, reply)
    asked = client.post(f"{url}/suggest", headers=acme.user).json()["data"]
    assert asked["can_confirm"] is False
    assert client.post(f"{url}/confirm-fix", headers=acme.user).status_code == 409


# A confirmed fix built from the ticket's own files is not reused; others are
@pytest.mark.parametrize("own_file", [True, False])
def test_confirmed_fix_reuse(client, make_org, own_file):
    acme = make_org("Acme")
    first = make_ticket(client, acme.user)
    url = f"/tickets/{first['id']}"
    params = {"ticket_id": first["id"]} if own_file else {}
    upload_vpn_note(client, acme.admin, "note.txt", **params)
    client.post(f"{url}/suggest", headers=acme.user)
    assert client.post(f"{url}/confirm-fix", headers=acme.user).status_code == 200
    # Asking again on the finished ticket must not change what was recorded
    assert client.post(f"{url}/suggest", headers=acme.user).json()["data"]["can_confirm"] is False

    later = make_ticket(client, acme.user)
    asked = client.post(f"/tickets/{later['id']}/suggest", headers=acme.user).json()["data"]
    assert (first["id"] in asked["based_on"]) is not own_file


# Gives a ticket a status and an agent directly in the database
def set_work(client, ticket, status, agent):
    with TestSession() as db:
        row = db.get(Ticket, UUID(ticket["id"]))
        row.status, row.assigned_to_id = status, UUID(user_id(client, agent))
        db.commit()


# The admin gets totals and per-agent numbers for their own organisation only
def test_admin_summary(client, make_org, add_user):
    acme, rival = make_org("Acme"), make_org("Other")
    busy = add_user(acme.admin, "busy@acme.com", "agent")
    upload_vpn_note(client, acme.admin, "general.txt")

    # Solved by the AI answer while assigned to the only agent
    by_ai = f"/tickets/{make_ticket(client, acme.user)['id']}"
    client.post(f"{by_ai}/escalate", headers=acme.user)
    client.post(f"{by_ai}/suggest", headers=acme.user)
    assert client.post(f"{by_ai}/confirm-fix", headers=acme.user).status_code == 200

    idle = add_user(acme.admin, "idle@acme.com", "agent")
    make_ticket(client, acme.user)  # stays open, no agent
    for status in (TicketStatus.IN_PROGRESS, TicketStatus.RESOLVED, TicketStatus.CLOSED):
        set_work(client, make_ticket(client, acme.user), status, busy)

    outsider = add_user(rival.admin, "agent@other.com", "agent")
    set_work(client, make_ticket(client, rival.user), TicketStatus.IN_PROGRESS, outsider)

    data = client.get("/tickets/summary", headers=acme.admin).json()["data"]
    assert data["by_status"] == {
        "open": 1, "escalated": 0, "in_progress": 1, "resolved": 2, "closed": 1}
    assert data["total"] == 5
    assert data["solved_by_ai"] == 1

    # Exact rows: no email, no other organisation's agent
    rows = {row["id"]: row for row in data["agents"]}
    assert rows == {
        user_id(client, busy): {
            "id": user_id(client, busy), "first_name": "Test", "open": 1, "solved": 2},
        user_id(client, idle): {
            "id": user_id(client, idle), "first_name": "Test", "open": 0, "solved": 0},
    }


# Only an admin may read the numbers
def test_summary_is_admin_only(client, make_org, add_user, superadmin):
    acme = make_org("Acme")
    agent = add_user(acme.admin, "agent@acme.com", "agent")
    for headers in (agent, acme.user, superadmin):
        assert client.get("/tickets/summary", headers=headers).status_code == 403
    assert client.get("/tickets/summary").status_code == 401


# An admin lists one agent's tickets: unfinished first, AI-solved ones marked
def test_admin_filters_by_agent(client, make_org, add_user):
    acme, rival = make_org("Acme"), make_org("Other")
    agent = add_user(acme.admin, "agent@acme.com", "agent")
    older, newer = make_ticket(client, acme.user), make_ticket(client, acme.user)
    make_ticket(client, acme.user)  # nobody's
    set_work(client, older, TicketStatus.IN_PROGRESS, agent)
    set_work(client, newer, TicketStatus.RESOLVED, agent)
    params = {"assigned_to": user_id(client, agent)}

    page = client.get("/tickets", headers=acme.admin, params=params).json()["data"]
    assert [t["id"] for t in page["items"]] == [older["id"], newer["id"]]
    assert page["total"] == 2
    assert page["items"][0]["solved_by_ai"] is False

    assert client.get("/tickets", headers=rival.admin, params=params).json()["data"]["total"] == 0
    for headers in (agent, acme.user):
        for path in ("/tickets", "/tickets/stats"):
            assert client.get(path, headers=headers, params=params).status_code == 403


# One row per file and ticket, for the admin's own organisation only
def test_admin_lists_documents(client, make_org, add_user, superadmin):
    acme, rival = make_org("Acme"), make_org("Other")
    agent = add_user(acme.admin, "agent@acme.com", "agent")
    ticket = make_ticket(client, acme.user)
    files = {"file": ("big.txt", b"Restart the VPN. " * 200)}  # several pieces
    assert client.post("/documents", headers=acme.admin, files=files).status_code == 202
    upload_vpn_note(client, acme.admin, "note.txt", ticket_id=ticket["id"])
    upload_vpn_note(client, rival.admin, "secret.txt")

    page = client.get("/documents", headers=acme.admin).json()["data"]
    assert page["total"] == 2
    assert page["items"] == [
        {"filename": "big.txt", "ticket_id": None, "ticket_title": None, "uploaded_by": "Test"},
        {"filename": "note.txt", "ticket_id": ticket["id"], "ticket_title": "VPN down",
         "uploaded_by": "Test"},
    ]
    second = client.get("/documents", headers=acme.admin, params={"limit": 1, "offset": 1})
    assert [d["filename"] for d in second.json()["data"]["items"]] == ["note.txt"]

    for headers in (agent, acme.user, superadmin):
        assert client.get("/documents", headers=headers).status_code == 403
    assert client.get("/documents").status_code == 401


# Only an admin may list people or move a ticket
def test_people_and_reassign_are_admin_only(client, make_org, add_user, superadmin):
    acme = make_org("Acme")
    agent = add_user(acme.admin, "agent@acme.com", "agent")
    ticket = make_ticket(client, acme.user)
    url = f"/tickets/{ticket['id']}/assign"
    body = {"agent_id": user_id(client, agent)}

    for headers in (agent, acme.user, superadmin):
        assert client.get("/users", headers=headers).status_code == 403
        assert client.patch(url, headers=headers, json=body).status_code == 403


# An admin adds agents and users to their own organisation only
def test_admin_adds_people_to_own_organisation_only(client, make_org):
    acme, rival = make_org("Acme"), make_org("Other")
    body = {"email": "new@acme.com", "first_name": "New", "password": PASSWORD}

    for role in ("admin", "superadmin"):
        response = client.post("/users", headers=acme.admin, json={**body, "role": role})
        assert response.status_code == 403

    # Naming another organisation changes nothing
    response = client.post("/users", headers=acme.admin,
                           json={**body, "role": "user", "tenant_id": rival.id})
    assert response.status_code == 201
    assert response.json()["data"]["tenant_id"] == acme.id


# Another organisation's people are neither listed nor assignable
def test_other_organisation_people_stay_hidden(client, make_org, add_user):
    acme, rival = make_org("Acme"), make_org("Other")
    outsider = add_user(rival.admin, "agent@other.com", "agent")
    ticket = make_ticket(client, acme.user)

    agents = client.get("/users", headers=acme.admin, params={"role": "agent"}).json()["data"]
    assert agents == []
    response = client.patch(f"/tickets/{ticket['id']}/assign", headers=acme.admin,
                            json={"agent_id": user_id(client, outsider)})
    assert response.status_code == 400


# Reassigning starts work on an open ticket; a finished one cannot move
def test_reassign_by_status(client, make_org, add_user):
    acme = make_org("Acme")
    agent = add_user(acme.admin, "agent@acme.com", "agent")
    ticket = make_ticket(client, acme.user)
    url = f"/tickets/{ticket['id']}/assign"
    body = {"agent_id": user_id(client, agent)}
    assert ticket["status"] == "open"

    moved = client.patch(url, headers=acme.admin, json=body).json()["data"]
    assert moved["status"] == "in_progress"
    assert moved["assigned_to_id"] == body["agent_id"]

    for status in (TicketStatus.RESOLVED, TicketStatus.CLOSED):
        set_work(client, ticket, status, agent)
        assert client.patch(url, headers=acme.admin, json=body).status_code == 409


# A used email or a short password adds nobody
def test_refused_person_is_not_added(client, make_org):
    acme = make_org("Acme")
    body = {"email": "user@acme.com", "first_name": "New", "password": PASSWORD, "role": "user"}
    assert client.post("/users", json=body, headers=acme.admin).status_code == 409

    short = {**body, "email": "new@acme.com", "password": "short"}
    assert client.post("/users", json=short, headers=acme.admin).status_code == 422

    assert len(client.get("/users", headers=acme.admin).json()["data"]) == 2
