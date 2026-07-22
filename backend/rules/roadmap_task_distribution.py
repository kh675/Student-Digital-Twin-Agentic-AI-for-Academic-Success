from __future__ import annotations

from typing import Dict, List


ALLOWED_ROADMAP_TAGS = set()

PHASE_TASK_ORDER = [
    "department",
    "career",
    "role",
    "role",
    "department",
    "career",
    "role",
    "role",
    "career",
    "role",
    "role",
    "soft_skill",
    "career",
    "role",
    "role",
    "role",
]

PHASE_TASK_SLOTS: Dict[str, List[Dict[str, object]]] = {
    phase_id: [{"type": task_type} for task_type in PHASE_TASK_ORDER]
    for phase_id in ("phase_1", "phase_2", "phase_3", "phase_4", "phase_5")
}

EXPECTED_SOURCE_DISTRIBUTION = {
    "department": 10,
    "career": 20,
    "role": 45,
    "soft_skill": 5,
}

TOTAL_GENERATED_TASKS = 80
