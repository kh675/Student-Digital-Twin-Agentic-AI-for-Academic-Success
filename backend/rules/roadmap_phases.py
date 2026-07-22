from __future__ import annotations

from typing import Dict, List


ROADMAP_PHASES: List[Dict[str, object]] = [
    {
        "phase_id": "phase_1",
        "phase_name": "Foundation Phase",
        "phase_order": 1,
        "total_tasks": 16,
        "purpose": "Build the fixed foundation tasks for the selected department, career, role, and soft skill path.",
    },
    {
        "phase_id": "phase_2",
        "phase_name": "Core Skills Phase",
        "phase_order": 2,
        "total_tasks": 16,
        "purpose": "Complete the fixed core skill tasks for the selected roadmap inputs.",
    },
    {
        "phase_id": "phase_3",
        "phase_name": "Intermediate Practice Phase",
        "phase_order": 3,
        "total_tasks": 16,
        "purpose": "Practice the fixed intermediate tasks for the selected roadmap inputs.",
    },
    {
        "phase_id": "phase_4",
        "phase_name": "Real Project Phase",
        "phase_order": 4,
        "total_tasks": 16,
        "purpose": "Apply the fixed real-project tasks for the selected roadmap inputs.",
    },
    {
        "phase_id": "phase_5",
        "phase_name": "Portfolio & Job Readiness Phase",
        "phase_order": 5,
        "total_tasks": 16,
        "purpose": "Finish the fixed portfolio and job-readiness tasks for the selected roadmap inputs.",
    },
]


PHASES_BY_ID = {str(phase["phase_id"]): phase for phase in ROADMAP_PHASES}
