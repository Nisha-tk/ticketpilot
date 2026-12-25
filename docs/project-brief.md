What it should achieve (goals)

- Take an incoming IT ticket and classify it (category and priority).
- Find the relevant fix from a knowledge base.
- Draft a reply and call tools when needed (check license status, create a follow-up task).
- Pause for a human before any risky action.
- Record everything the agent did, and measure how often it is right.


Functional requirements (what the system does)
ˍ Create and view tickets through an API
ˍ Upload knowledge-base articles and search them by meaning
ˍ Run the agent on a ticket in the background
ˍ Two tools, one of them marked risky
ˍ Approve or reject a paused action
ˍ Login with roles (agent, approver, admin), separated per tenant
ˍ Audit log of every agent step
ˍ A stats endpoint: tickets resolved, escalated, accuracy_

Non-functional requirements (how well it does it)
- Reliable: failed jobs retry, and the same ticket is never processed twice
- Safe: one tenant can never see another’s data, and the agent has a step limit so it can’t  loop forever
- Observable: logs, plus latency and LLM cost per ticket
- Runnable: one docker compose up starts everything, and it is deployed with a live URL



Success targets (set your own numbers; these are starting guesses)
- At least 85% correct category on your eval set of 40 to 50 tickets
- At least 80% correct tool choice
- 100% of risky actions blocked until approved
- A ticket processed in under 30 seconds