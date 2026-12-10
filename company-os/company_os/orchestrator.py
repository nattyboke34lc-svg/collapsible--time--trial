"""Task routing and shared-memory orchestration."""
from .agents import load_agents, get_agent

VALID = {a["id"] for a in load_agents()}
ROUTES = {
    "marketing": "cmo", "growth": "cmo", "content": "cmo",
    "finance": "cfo", "budget": "cfo", "cost": "cfo",
    "operations": "coo", "execution": "coo", "process": "coo",
    "technology": "cto", "engineering": "cto", "code": "cto",
    "vision": "founder", "mission": "founder",
    "governance": "board", "risk": "board", "oversight": "board"
}

class Orchestrator:
    def __init__(self, store):
        self.store = store

    def route(self, department):
        key = (department or "ceo").strip().lower()
        return ROUTES.get(key, key if key in VALID else "ceo")

    def run_task(self, task_id):
        task = self.store.get_task(task_id)
        if not task:
            raise ValueError("Task not found")
        agent_id = self.route(task["department"])
        result = get_agent(agent_id).work(task)
        self.store.remember("agent_output", result)
        self.store.log(agent_id, "task_processed", {"task_id": task_id, "deliverable": result["deliverable"]})
        self.store.set_task(task_id, "awaiting_human_review")
        return result

    def run_all_pending(self):
        outputs = []
        for task in self.store.tasks():
            if task["status"] == "pending":
                outputs.append(self.run_task(task["id"]))
        return outputs
