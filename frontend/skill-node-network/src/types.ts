export type SkillType = "learned" | "missing";

export type SkillNetworkSkill = {
  id: string;
  name: string;
  type: SkillType;
  progress: number;
  description?: string;
  relatedTasks?: string[];
};

export type SkillNodePosition = {
  id: string;
  position: [number, number, number];
};

export type SkillColorState = {
  color: string;
  glow: string;
  label: "Red" | "Yellow" | "Green" | "Blue";
};

export type ExistingDigitalTwinProfile = {
  student_id?: string;
  overall_progress?: number;
  input_summary?: Record<string, unknown>;
  digital_twin?: Record<string, unknown>;
  progress?: Record<string, unknown>;
};
