"""Rule-based department agents. No model/API calls are made."""
import json
from pathlib import Path

CONFIG = Path(__file__).resolve().parents[1] / "config" / "agents.json"

def load_agents():
    return json.loads(CONFIG.read_text(encoding="utf-8"))["agents"]

class Agent:
    def __init__(self, spec):
        self.spec = spec
        self.id = spec["id"]
        self.title = spec["title"]

    def work(self, task):
        title = task["title"]
        description = task.get("description", "")
        base = {
            "agent": self.id,
            "agent_title": self.title,
            "task_id": task["id"],
            "task_title": title,
            "status": "draft_for_human_review",
            "approval_required": True,
            "note": "This is a structured draft, not an externally executed action."
        }
        if self.id == "cfo":
            base["deliverable"] = "Financial review checklist"
            base["recommendation"] = [
                "List one-time and recurring costs separately.",
                "Record currency, source and date for every estimate.",
                "Show a conservative, expected and optimistic scenario.",
                "Do not commit funds without explicit human approval."
            ]
        elif self.id == "cmo":
            base["deliverable"] = "Marketing brief"
            base["recommendation"] = [
                "Define the audience and the single desired action.",
                "Write one clear message and three content variations.",
                "Choose a measurable metric before publishing.",
                "Label assumptions; do not invent audience or performance data."
            ]
        elif self.id == "coo":
            base["deliverable"] = "Execution plan"
            base["recommendation"] = [
                "Break the outcome into tasks small enough to verify.",
                "Assign a human owner and a due date to each task.",
                "Record blockers and define what 'done' means.",
                "Review progress before marking the work complete."
            ]
        elif self.id == "cto":
            base["deliverable"] = "Technical plan"
            base["recommendation"] = [
                "Describe the user problem and acceptance criteria.",
                "Choose the smallest maintainable implementation.",
                "Add tests and document known limitations.",
                "Keep secrets out of source control; require review before deployment."
            ]
        elif self.id == "founder":
            base["deliverable"] = "Vision alignment review"
            base["recommendation"] = [
                "State how this supports the Collapsible Time experience.",
                "Identify the user value and the problem being solved.",
                "Name the trade-off and what should not be built yet.",
                "Keep the long-term Nexaful vision separate from immediate MVP scope."
            ]
        elif self.id == "board":
            base["deliverable"] = "Governance review"
            base["recommendation"] = [
                "What evidence supports this proposal?",
                "What assumptions could make it fail?",
                "What are the financial, privacy, safety and reputational risks?",
                "Which decisions require founder approval before proceeding?"
            ]
        else:
            base["deliverable"] = "Coordination brief"
            base["recommendation"] = [
                "Clarify the intended outcome and success measure.",
                "Route work to the appropriate department.",
                "Identify dependencies, owner and next checkpoint.",
                "Escalate high-impact decisions for human approval."
            ]
        base["context"] = description[:2000]
        return base

def get_agent(agent_id):
    for spec in load_agents():
        if spec["id"] == agent_id:
            return Agent(spec)
    raise KeyError(f"Unknown agent: {agent_id}")
