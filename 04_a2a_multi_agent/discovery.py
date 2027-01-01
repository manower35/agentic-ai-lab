from typing import Any, Dict, List, Optional

SAMPLE_AGENT_CARDS: List[Dict[str, Any]] = [
    {
        "name": "ResearcherAgent",
        "description": "Gathers facts and summarizes documents.",
        "version": "1.0.0",
        "supportedInterfaces": [
            {
                "url": "http://localhost:8001/a2a/v1",
                "protocolBinding": "JSONRPC",
                "protocolVersion": "1.0",
            }
        ],
        "capabilities": {"streaming": True, "pushNotifications": False},
        "skills": [
            {
                "id": "research_topic",
                "name": "Research topic",
                "description": "Researches a topic and returns structured findings.",
                "tags": ["research", "summary"],
            }
        ],
    },
    {
        "name": "WriterAgent",
        "description": "Turns research findings into clear beginner-friendly guides.",
        "version": "1.0.0",
        "supportedInterfaces": [
            {
                "url": "http://localhost:8002/a2a/v1",
                "protocolBinding": "JSONRPC",
                "protocolVersion": "1.0",
            }
        ],
        "capabilities": {"streaming": False, "pushNotifications": False},
        "skills": [
            {
                "id": "write_guide",
                "name": "Write guide",
                "description": "Writes a structured markdown guide from notes.",
                "tags": ["writing", "markdown"],
            }
        ],
    },
]


def evaluate_agents(
    candidates: List[Dict[str, Any]],
    required_skills: List[str],
    required_caps: Optional[Dict[str, bool]] = None,
) -> Optional[Dict[str, Any]]:
    """Return the first candidate agent matching required skills and capabilities."""
    matches = [
        a
        for a in candidates
        if all(skill in {s["id"] for s in a["skills"]} for skill in required_skills)
    ]
    if required_caps:
        matches = [
            a
            for a in matches
            if all(a["capabilities"].get(k) == v for k, v in required_caps.items())
        ]
    return matches[0] if matches else None
