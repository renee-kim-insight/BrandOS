"""The showcase deck: every layout and background once, with photo placeholders. Used by examples/build.py."""


def showcase(d, name: str):
    """Fill a BrandDeck with the showcase slides. name is the brand name, for the meta line and contact."""
    d.title("Agent experience platform", "Platform team update", meta=f"{name} · December 2026", image=True)
    d.agenda("What we'll cover", [("Where we are", "Adoption, usage and what changed this quarter"), ("What people told us", "Interviews with twelve agent owners"), ("The plan", "Three workstreams, January to March"), ("What we need", "Budget, people and one decision")], kicker="Agenda")
    d.section("Where we are", "Adoption, usage and what changed this quarter", background="dark")
    d.statement("Agents are only useful when people **trust what they're asking for**.", background="aura")
    d.stats("Q4 at a glance", [("42", "Agents live"), ("1,280", "Monthly users"), ("+38%", "Usage vs Q3")], caption="All figures from the agent store, Nov 30, 2026.", kicker="Numbers", icons=["bot", "users", "trending-up"], background="aura")
    d.kpi("Monthly users", "1,280", "people used an agent in November", ["Jul", "Aug", "Sep", "Oct", "Nov"], {"Users": [410, 560, 780, 1010, 1280]}, kind="line", kicker="Usage", detail="Usage tripled after the shared cards shipped in September.")
    d.big_number("50%", "fewer service desk tickets", "Since the service desk agent moved to the shared cards in September.")
    d.section("What people told us", "Interviews with twelve agent owners", background="glow")
    d.icon_grid("What the platform gives every agent", [("layers", "Shared components", "Cards, documents and decks that already follow the brand."), ("shield-check", "Built-in review", "Accessibility and brand checks before anything ships."), ("workflow", "One workflow", "The same steps from idea to launch for every team."), ("message-square", "Clear replies", "Answers that say what the agent did and what it needs."), ("gauge", "Usage at a glance", "Every agent's adoption in one dashboard."), ("graduation-cap", "Training", "Office hours and guides for agent owners.")], kicker="Capabilities", background="aura")
    d.numbered("What we heard", [("Trust comes first", "People stop using an agent the first time it guesses."), ("Consistency matters", "Owners want every agent to look and sound the same."), ("Speed to launch", "Teams wait weeks for design and brand reviews.")], kicker="Findings")
    d.quote("The new cards cut our support tickets in half. People finally know what the agent is asking.", "Dana Ruiz, Service Desk lead", title="Customer voice")
    d.section("The plan", "Three workstreams, January to March", background="primary")
    d.cards("Three ways forward", [("Build", "Own the roadmap and the data. Nine months to launch, full control of the brand."), ("Buy", "Live in six weeks. Less control over how agents look and sound."), ("Partner", "A shared roadmap with a partner. Three months to launch, fully on brand.")], labels=["Option A", "Option B", "Option C"], kicker="Options", background="glow")
    d.two_column("Partner, not build", ("Build", ["Nine months to launch", "$640K in year one", "We maintain everything"]), ("Partner", ["Three months to launch", "$320K in year one", "Shared maintenance, our brand"]), kicker="Recommendation", highlight=1)
    d.process("How an agent launches", [("Brief", "The owner describes the job and the audience."), ("Build", "Built on the shared components."), ("Review", "Brand and accessibility checks run."), ("Launch", "Published to the agent store.")], kicker="Process", icons=["file-text", "code", "clipboard-check", "rocket"])
    d.timeline("The plan", [("Jan 12", "Pilot", "Two agents on the new platform with the Platform team."), ("Feb 2", "New agents", "Every new agent ships on the shared components."), ("Mar 1", "Training", "Agent owners trained, office hours weekly."), ("Mar 31", "Everyone moved", "Existing agents migrated and retired.")], kicker="Timeline", current=1)
    d.rings("How ready we are", [(0.92, "Brand components", "Cards, documents and decks"), (0.71, "Agent templates", "Eight of eleven done"), (0.48, "Teams approval", "Security review in progress")], kicker="Readiness", background="aura")
    d.table("Budget by workstream", ["Workstream", "Owner", "Status", "Budget"], [["Agent cards", "Platform team", "On track", "$120K"], ["Word and PowerPoint", "Brand team", "At risk", "$80K"], ["Teams rollout", "IT", "Blocked", "$45K"], ["Training", "Enablement", "Planned", "$75K"]], numeric=[3], caption="Year-one total: $320K.", kicker="Budget")
    d.split("A pilot with two teams", body="The Platform and Service Desk teams move their agents first, so we learn on real work before everyone else moves.", points=["Starts January 12", "Weekly check-ins", "Go or no-go on February 2"], kicker="Pilot")
    d.gallery("From the pilot workshops", 4, kicker="Pilot")
    d.team("Who's involved", [("Dana Ruiz", "Service Desk lead"), ("Sam Lee", "Finance"), ("Priya Shah", "Marketing"), ("Alex Chen", "Platform team")], kicker="Team")
    d.bullets("What we need from you", ["Approve the $320K year-one budget", "Name an owner for the Teams rollout", "Choose the partner by January 5"], lead="One decision and two names.", kicker="The ask", numbered=True)
    d.photo("People finally know what the agent is asking", kicker="What we heard", caption="Twelve interviews with agent owners, November 2026.")
    d.closing("Thank you", "Questions, or a walkthrough of the pilot?", contact=[f"Platform team · {name}", "agent-platform@example.com"])
    return d
