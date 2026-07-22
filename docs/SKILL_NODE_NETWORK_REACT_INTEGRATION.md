# Skill Node Network React Integration

The current app does not have a React frontend or a `package.json`; it has an ASP.NET MVC frontend and a Streamlit dashboard. The React Three Fiber implementation lives in `frontend/skill-node-network` so it can be embedded without disturbing the existing MVC avatar code.

## Files Added

- `frontend/skill-node-network/package.json`
- `frontend/skill-node-network/src/components/SkillNetworkScene.tsx`
- `frontend/skill-node-network/src/components/SkillNode.tsx`
- `frontend/skill-node-network/src/components/SkillInfoPanel.tsx`
- `frontend/skill-node-network/src/components/SkillConnectionLines.tsx`
- `frontend/skill-node-network/src/utils/layout.ts`
- `frontend/skill-node-network/src/utils/skillData.ts`

## Commands

Node/npm were not available in this environment. On a machine with Node installed:

```bat
cd frontend\skill-node-network
npm install
npm run dev
```

To build:

```bat
cd frontend\skill-node-network
npm run build
```

To build the embeddable MVC bundle:

```bat
cd frontend\skill-node-network
npm run build:embed
```

## MVC Embed Path

The MVC layout already builds avatar skill data in `Views/Shared/_Layout.cshtml` and listens for `dt-roadmap-progress-change`. After building the React package, embed the compiled bundle and mount it where the current `#globalSkillsAvatar` panel is rendered.

Use `buildSkillNetworkSkills(profile, progressOverride)` to map the existing MVC profile into:

```ts
{
  id: string;
  name: string;
  type: "learned" | "missing";
  progress: number;
  description?: string;
  relatedTasks?: string[];
}
```

When `dt-roadmap-progress-change` fires, call the mounted network's `update({ profile, progress: event.detail })`. The adapter keeps Learned Skills blue, Missing Skills red/yellow/green by progress, and moves a skill to Learned when progress reaches `100`.
