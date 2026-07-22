import { useEffect, useState } from "react";
import { SkillNetworkScene } from "./components/SkillNetworkScene";
import { previewSkills } from "./demoData";
import type { ExistingDigitalTwinProfile, SkillNetworkSkill } from "./types";
import { buildSkillNetworkSkills, normalizeSkillList } from "./utils/skillData";

type BootstrapPayload = {
  skills?: SkillNetworkSkill[];
  profile?: ExistingDigitalTwinProfile;
  progress?: Record<string, unknown>;
  avatarLabel?: string;
};

declare global {
  interface Window {
    SkillNetworkBootstrap?: BootstrapPayload;
  }
}

export function App() {
  const [payload, setPayload] = useState<BootstrapPayload>(() => readBootstrapPayload());

  useEffect(() => {
    function handleUpdate(event: Event) {
      const customEvent = event as CustomEvent<BootstrapPayload>;
      setPayload(current => ({ ...current, ...customEvent.detail }));
    }

    window.addEventListener("skill-network:update", handleUpdate);
    return () => window.removeEventListener("skill-network:update", handleUpdate);
  }, []);

  const skills = resolveSkills(payload);

  return (
    <main className="skill-network-page">
      <SkillNetworkScene skills={skills} avatarLabel={payload.avatarLabel} />
    </main>
  );
}

function readBootstrapPayload(): BootstrapPayload {
  if (typeof window === "undefined") {
    return {};
  }

  return window.SkillNetworkBootstrap ?? {};
}

function resolveSkills(payload: BootstrapPayload): SkillNetworkSkill[] {
  if (Array.isArray(payload.skills) && payload.skills.length) {
    return normalizeSkillList(payload.skills);
  }

  if (payload.profile) {
    return buildSkillNetworkSkills(payload.profile, payload.progress);
  }

  return previewSkills;
}
