# Digital Twin Skill Node Network

React Three Fiber implementation of the futuristic floating skill-node network.

This package is separate because the current project frontend is ASP.NET MVC/static JavaScript and Streamlit, not a React frontend.

## Run

```bat
cd frontend\skill-node-network
npm install
npm run dev
```

## Build

```bat
cd frontend\skill-node-network
npm run build
```

## Data Contract

`SkillNetworkScene` receives skills with this shape:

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

Use `buildSkillNetworkSkills(profile, progressOverride)` from `src/utils/skillData.ts` to transform the existing MVC profile, roadmap, and progress payload into this shape.
