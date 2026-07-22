import type { SkillNetworkSkill } from "./types";

export const previewSkills: SkillNetworkSkill[] = [
  {
    id: "python",
    name: "Python",
    type: "learned",
    progress: 100,
    description: "Submitted in the student form.",
    relatedTasks: ["Foundation: Build a small Python automation exercise."]
  },
  {
    id: "sql",
    name: "SQL",
    type: "missing",
    progress: 50,
    relatedTasks: ["Core Skills: Complete joins, grouping, and dashboard queries."]
  },
  {
    id: "machinelearning",
    name: "Machine Learning",
    type: "missing",
    progress: 25,
    relatedTasks: ["Intermediate: Train and evaluate a baseline model."]
  },
  {
    id: "datavisualization",
    name: "Data Visualization",
    type: "missing",
    progress: 74,
    relatedTasks: ["Portfolio: Publish a dashboard with annotated findings."]
  },
  {
    id: "communication",
    name: "Communication",
    type: "learned",
    progress: 100,
    relatedTasks: ["Job Readiness: Present the roadmap progress summary."]
  }
];
