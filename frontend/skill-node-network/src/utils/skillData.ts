import type {
  ExistingDigitalTwinProfile,
  SkillColorState,
  SkillNetworkSkill,
  SkillType
} from "../types";

const COLOR_STATES: Record<SkillColorState["label"], SkillColorState> = {
  Red: { color: "#ef4444", glow: "rgba(239, 68, 68, 0.72)", label: "Red" },
  Yellow: { color: "#facc15", glow: "rgba(250, 204, 21, 0.68)", label: "Yellow" },
  Green: { color: "#22c55e", glow: "rgba(34, 197, 94, 0.68)", label: "Green" },
  Blue: { color: "#2a6df4", glow: "rgba(42, 109, 244, 0.76)", label: "Blue" }
};

export function calculateSkillColor(skill: SkillNetworkSkill): SkillColorState {
  const progress = clampProgress(skill.progress);

  if (skill.type === "learned" || progress >= 100) {
    return COLOR_STATES.Blue;
  }

  if (progress <= 33) {
    return COLOR_STATES.Red;
  }

  if (progress <= 66) {
    return COLOR_STATES.Yellow;
  }

  return COLOR_STATES.Green;
}

export function normalizeSkill(rawSkill: Partial<SkillNetworkSkill> & { status?: string }, index = 0): SkillNetworkSkill {
  const name = cleanText(rawSkill.name, `Skill ${index + 1}`);
  const progress = clampProgress(rawSkill.progress);
  const type = normalizeSkillType(rawSkill.type, rawSkill.status, progress);

  return {
    id: cleanText(rawSkill.id, key(name) || `skill-${index + 1}`),
    name,
    type,
    progress: type === "learned" ? 100 : progress,
    description: cleanOptionalText(rawSkill.description),
    relatedTasks: arrayValue(rawSkill.relatedTasks).slice(0, 6)
  };
}

export function normalizeSkillList(skills: Array<Partial<SkillNetworkSkill> & { status?: string }>): SkillNetworkSkill[] {
  return uniqueByKey(skills.map((skill, index) => normalizeSkill(skill, index)));
}

export function buildSkillNetworkSkills(
  profile: ExistingDigitalTwinProfile,
  progressOverride: Record<string, unknown> = {}
): SkillNetworkSkill[] {
  const input = plainObject(profile.input_summary);
  const twin = plainObject(profile.digital_twin);
  const roadmap = plainObject(twin.roadmap);
  const progress = {
    ...plainObject(profile.progress),
    ...plainObject(twin.roadmap_progress),
    ...progressOverride
  };

  const learnedBase = unique(arrayValue(twin.learned_skills ?? roadmap.learned_skills));
  const missingBase = unique(arrayValue(twin.missing_skills ?? roadmap.missing_skills));
  const requiredSkills = unique(arrayValue(twin.required_skills ?? roadmap.required_skills));
  const roadmapSkills = roadmapSkillNames(roadmap);
  const progressRows = Array.isArray(progress.skill_progress) ? progress.skill_progress : [];
  const progressMap = new Map(
    progressRows
      .filter((row): row is Record<string, unknown> => Boolean(row) && typeof row === "object")
      .map(row => [key(row.name), clampProgress(row.progress)] as [string, number])
  );
  const progressTaskMap = new Map(
    progressRows
      .filter((row): row is Record<string, unknown> => Boolean(row) && typeof row === "object")
      .map(row => [key(row.name), arrayValue(row.tasks ?? row.relatedTasks).slice(0, 6)] as [string, string[]])
  );
  const taskMap = buildRelatedTaskMap(roadmap);
  const descriptionMap = buildDescriptionMap(twin, roadmap);

  const skillNames = roadmapSkills.length
    ? roadmapSkills
    : unique([
        ...learnedBase,
        ...missingBase,
        ...requiredSkills,
        ...progressRows.map(row => (row && typeof row === "object" ? String((row as Record<string, unknown>).name ?? "") : ""))
      ]);
  const learnedKeys = new Set(learnedBase.map(key));

  return skillNames
    .map((name, index) => {
      const id = key(name);
      const explicitProgress = progressMap.get(id);
      const isLearned = Number(explicitProgress ?? 0) >= 100 || (explicitProgress === undefined && learnedKeys.has(id));
      const progressValue = isLearned ? 100 : clampProgress(explicitProgress ?? 0);
      const type: SkillType = progressValue >= 100 ? "learned" : "missing";

      return normalizeSkill(
        {
          id,
          name,
          type,
          progress: progressValue,
          description: descriptionMap.get(id),
          relatedTasks: unique([...(taskMap.get(id) ?? []), ...(progressTaskMap.get(id) ?? [])]).slice(0, 6)
        },
        index
      );
    })
    .sort((a, b) => {
      const typeRank = a.type === b.type ? 0 : a.type === "missing" ? -1 : 1;
      return typeRank || a.progress - b.progress || a.name.localeCompare(b.name);
    });
}

export function skillTypeLabel(type: SkillType): "Learned Skill" | "Missing Skill" {
  return type === "learned" ? "Learned Skill" : "Missing Skill";
}

function normalizeSkillType(type: unknown, status: unknown, progress: number): SkillType {
  if (type === "learned" || String(status || "").toLowerCase() === "learned" || progress >= 100) {
    return "learned";
  }

  return "missing";
}

function buildRelatedTaskMap(roadmap: Record<string, unknown>): Map<string, string[]> {
  const map = new Map<string, string[]>();
  const phases = Array.isArray(roadmap.phases) ? roadmap.phases : [];

  phases.forEach(phaseItem => {
    const phase = plainObject(phaseItem);
    const phaseTitle = cleanText(phase.title ?? phase.phase_name ?? phase.tag, "Roadmap Phase");
    const phaseSkills = arrayValue(phase.skills).filter(skill => !String(skill).includes(":"));
    const taskRows = Array.isArray(phase.tasks) ? phase.tasks : [];

    taskRows.forEach(taskItem => {
      const task = plainObject(taskItem);
      const skillName = cleanText(task.skillLamp ?? task.skill_lamp ?? task.related_skill, "");
      const taskTitle = cleanText(task.title ?? task.task_title, "");

      if (!skillName || !taskTitle) {
        return;
      }

      addTask(map, skillName, `${phaseTitle}: ${taskTitle}`);
    });

    if (taskRows.length) {
      return;
    }

    const fallbackTasks = [
      ...arrayValue(phase.actions),
      ...arrayValue(phase.projects).map(project => `Build portfolio evidence: ${project}.`),
      ...(Array.isArray(phase.courses) ? phase.courses : []).map(courseItem => {
        const course = plainObject(courseItem);
        return `Complete the matched course: ${cleanText(course.course_name ?? course.title, "Course")}.`;
      })
    ];

    phaseSkills.forEach(skillName => {
      fallbackTasks.slice(0, 4).forEach(task => addTask(map, skillName, `${phaseTitle}: ${task}`));
    });
  });

  return map;
}

function buildDescriptionMap(twin: Record<string, unknown>, roadmap: Record<string, unknown>): Map<string, string> {
  const map = new Map<string, string>();
  const descriptions = [...arrayItems(twin.skill_descriptions), ...arrayItems(roadmap.skill_descriptions)];

  descriptions.forEach(item => {
    if (typeof item !== "object" || item === null) {
      return;
    }

    const row = item as Record<string, unknown>;
    const name = cleanText(row.name ?? row.skill, "");
    const description = cleanOptionalText(row.description);

    if (name && description) {
      map.set(key(name), description);
    }
  });

  return map;
}

function roadmapSkillNames(roadmap: Record<string, unknown>): string[] {
  const phases = Array.isArray(roadmap.phases) ? roadmap.phases : [];

  return unique(
    phases.flatMap(phaseItem => {
      const phase = plainObject(phaseItem);
      const tasks = Array.isArray(phase.tasks) ? phase.tasks : [];
      return [
        ...arrayValue(phase.skills).filter(skill => !String(skill).includes(":")),
        ...tasks.map(taskItem => {
          const task = plainObject(taskItem);
          return String(task.skillLamp ?? task.skill_lamp ?? task.related_skill ?? "");
        })
      ];
    })
  );
}

function addTask(map: Map<string, string[]>, skillName: string, task: string): void {
  const id = key(skillName);
  const rows = map.get(id) ?? [];
  map.set(id, unique([...rows, task]).slice(0, 6));
}

export function clampProgress(value: unknown): number {
  const number = Number(value);
  return Number.isFinite(number) ? Math.max(0, Math.min(100, Math.round(number))) : 0;
}

export function key(value: unknown): string {
  return String(value ?? "")
    .trim()
    .toLowerCase()
    .replace(/[^a-z0-9#+]+/g, "");
}

function cleanText(value: unknown, fallback: string): string {
  const text = String(value ?? "").trim();
  return text || fallback;
}

function cleanOptionalText(value: unknown): string | undefined {
  const text = String(value ?? "").trim();
  return text || undefined;
}

function arrayValue(value: unknown): string[] {
  if (Array.isArray(value)) {
    return value.map(item => String(item ?? "").trim()).filter(Boolean);
  }

  if (value === null || value === undefined) {
    return [];
  }

  const text = String(value).trim();
  return text ? [text] : [];
}

function arrayItems(value: unknown): unknown[] {
  return Array.isArray(value) ? value : [];
}

function unique(values: string[]): string[] {
  const seen = new Set<string>();
  return values.filter(value => {
    const normalized = key(value);
    if (!normalized || seen.has(normalized)) {
      return false;
    }

    seen.add(normalized);
    return true;
  });
}

function uniqueByKey(skills: SkillNetworkSkill[]): SkillNetworkSkill[] {
  const rows = new Map<string, SkillNetworkSkill>();

  skills.forEach(skill => {
    const existing = rows.get(skill.id);
    if (!existing || skill.progress > existing.progress) {
      rows.set(skill.id, skill);
    }
  });

  return Array.from(rows.values());
}

function plainObject(value: unknown): Record<string, unknown> {
  return value && typeof value === "object" && !Array.isArray(value) ? (value as Record<string, unknown>) : {};
}
