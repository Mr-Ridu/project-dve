"""Event programme behind /events-and-seminars/.

The site keeps no event database on purpose: these are the sessions Techno Mate
runs on a recurring basis, so the page can never show a date that has already
passed. Edit FEATURED or GROUPS below to change what the page shows; each event
needs a title, a when/where line, a short summary and a call to action.

``cta_url`` holds a Django URL name so the template can reverse it.
"""

FEATURED = {
    "kind": "E-Tender School",
    "title": "E-Tender School — practical bid training",
    "when": "Next session on request",
    "where": "Dhaka, or at your office",
    "summary": (
        "A working session on public and private electronic tenders: e-GP registration, "
        "eligibility, document preparation, technical compliance, pricing schedules and "
        "online submission — built around live tenders from the sectors we serve."
    ),
    "points": [
        "Tender search and eligibility review",
        "Document preparation and technical compliance",
        "Pricing schedules, submission and post-award steps",
    ],
    "cta_label": "Request a seat",
    "cta_url": "core:contact",
}

GROUPS = [
    {
        "id": "training",
        "title": "Training",
        "blurb": "Hands-on sessions for the teams that run and maintain the equipment.",
        "events": [
            {
                "title": "Operator training at commissioning",
                "meta": "With every installation",
                "summary": (
                    "Before handover our engineers walk your operators through start-up, "
                    "changeover, routine checks and safe shutdown on the machine you have bought."
                ),
                "cta_label": "Plan a commissioning",
                "cta_url": "core:services",
            },
            {
                "title": "Maintenance & troubleshooting workshop",
                "meta": "Scheduled around your shutdown",
                "summary": (
                    "Planned maintenance, fault finding and spares identification for the "
                    "equipment on your line, run with your maintenance team on your own machines."
                ),
                "cta_label": "Request a workshop",
                "cta_url": "core:contact",
            },
        ],
    },
    {
        "id": "demonstrations",
        "title": "Demonstrations",
        "blurb": "See the technology work before a specification is agreed.",
        "events": [
            {
                "title": "Learn & Education Series presentation",
                "meta": "On site or online",
                "summary": (
                    "Product demonstrations, application walkthroughs and technical briefings "
                    "arranged around a specific machine, a production line or a sector challenge."
                ),
                "cta_label": "Book a presentation",
                "cta_url": "core:presentations",
            },
            {
                "title": "E-Tender Management workspace walkthrough",
                "meta": "Online, 45 minutes",
                "summary": (
                    "A guided tour of the tender workspace: participants, tender records, bids "
                    "and reports kept together so the team can see what is pending and what is due."
                ),
                "cta_label": "See the workspace",
                "cta_url": "core:e-tender-management",
            },
        ],
    },
    {
        "id": "briefings",
        "title": "Briefings & roundtables",
        "blurb": "Sector conversations for project, process and procurement teams.",
        "events": [
            {
                "title": "On-site technical briefing",
                "meta": "At your plant",
                "summary": (
                    "When a production team needs to understand equipment it now runs, we come "
                    "to the line and explain how it works, what it needs and how to keep it running."
                ),
                "cta_label": "Arrange a briefing",
                "cta_url": "core:contact",
            },
            {
                "title": "Sector roundtable",
                "meta": "Dhaka · by arrangement",
                "summary": (
                    "Plant, energy, automation, steel and pharma teams in one room with our "
                    "engineers — practical discussion on capacity, utilities, uptime and support."
                ),
                "cta_label": "Join the next roundtable",
                "cta_url": "core:contact",
            },
        ],
    },
]

# The three resource pages that read as "recent news" on the events page.
RECENT = [
    {
        "label": "Daily update",
        "title": "Project notes, tender deadlines and product availability",
        "summary": "What has reached our desk this month, from tender support to stock.",
        "image": "images/news/latest-news.webp",
        "alt": "Aerial view of a city waterfront and skyline",
        "cta_label": "Read the update",
        "cta_url": "core:daily-update",
    },
    {
        "label": "Presentations",
        "title": "Walkthroughs of the systems we supply",
        "summary": "Our engineers and project teams explain the equipment, step by step.",
        "image": "images/news/presentations.jpg",
        "alt": "Engineers reviewing a system on a laptop",
        "cta_label": "Open the library",
        "cta_url": "tutorials:list",
    },
    {
        "label": "E-Tender Management",
        "title": "From portal registration to the award",
        "summary": "How our tender desk keeps every bid compliant, on time and on record.",
        "image": "images/news/case-studies.jpg",
        "alt": "Engineers walking through a production facility",
        "cta_label": "How it works",
        "cta_url": "core:e-tender-management",
    },
]
