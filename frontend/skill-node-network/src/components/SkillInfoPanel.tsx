import type { SkillNetworkSkill } from "../types";
import { calculateSkillColor, skillTypeLabel } from "../utils/skillData";

type SkillInfoPanelProps = {
  skill: SkillNetworkSkill | null;
  onClose: () => void;
};

export function SkillInfoPanel({ skill, onClose }: SkillInfoPanelProps) {
  if (!skill) {
    return null;
  }

  const colorState = calculateSkillColor(skill);
  const tasks = skill.relatedTasks?.filter(Boolean).slice(0, 6) ?? [];

  return (
    <aside className="skill-info-panel" aria-live="polite">
      <button className="skill-info-close" type="button" onClick={onClose} aria-label="Close skill details">
        Close
      </button>
      <span className="skill-info-type">{skillTypeLabel(skill.type)}</span>
      <h2>{skill.name}</h2>
      <div className="skill-info-meter">
        <strong>{skill.progress}%</strong>
        <span>{colorState.label}</span>
      </div>
      <div className="skill-info-progress" aria-label={`${skill.progress}% progress`}>
        <span style={{ width: `${skill.progress}%`, backgroundColor: colorState.color, boxShadow: `0 0 18px ${colorState.glow}` }} />
      </div>
      <dl>
        <div>
          <dt>Skill type</dt>
          <dd>{skillTypeLabel(skill.type)}</dd>
        </div>
        <div>
          <dt>Current status/color</dt>
          <dd>{colorState.label}</dd>
        </div>
      </dl>
      {skill.description && <p className="skill-info-description">{skill.description}</p>}
      <section>
        <h3>Related Roadmap Tasks</h3>
        {tasks.length ? (
          <ul>
            {tasks.map(task => (
              <li key={task}>{task}</li>
            ))}
          </ul>
        ) : (
          <p className="skill-info-empty">No related roadmap tasks are linked yet.</p>
        )}
      </section>
    </aside>
  );
}
