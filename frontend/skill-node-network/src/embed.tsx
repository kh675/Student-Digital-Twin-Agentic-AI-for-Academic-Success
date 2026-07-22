import { createRoot, type Root } from "react-dom/client";
import { SkillNetworkScene } from "./components/SkillNetworkScene";
import type { ExistingDigitalTwinProfile, SkillNetworkSkill } from "./types";
import { buildSkillNetworkSkills, normalizeSkillList } from "./utils/skillData";
import "./styles.css";

type MountOptions = {
  skills?: SkillNetworkSkill[];
  profile?: ExistingDigitalTwinProfile;
  progress?: Record<string, unknown>;
  avatarLabel?: string;
};

type MountedSkillNetwork = {
  update: (options: MountOptions) => void;
  destroy: () => void;
};

export function mountSkillNetwork(container: Element, options: MountOptions = {}): MountedSkillNetwork {
  const root = createRoot(container);
  let currentOptions: MountOptions = { ...options };

  function render(nextOptions: MountOptions) {
    const skills = Array.isArray(nextOptions.skills) && nextOptions.skills.length
      ? normalizeSkillList(nextOptions.skills)
      : nextOptions.profile
        ? buildSkillNetworkSkills(nextOptions.profile, nextOptions.progress)
        : [];

    root.render(<SkillNetworkScene skills={skills} avatarLabel={nextOptions.avatarLabel} />);
  }

  render(options);

  return {
    update(nextOptions: MountOptions) {
      currentOptions = { ...currentOptions, ...nextOptions };
      render(currentOptions);
    },
    destroy() {
      root.unmount();
    }
  };
}

declare global {
  interface Window {
    SkillNodeNetwork?: {
      mount: typeof mountSkillNetwork;
    };
  }
}

if (typeof window !== "undefined") {
  window.SkillNodeNetwork = { mount: mountSkillNetwork };
}
