import { Canvas } from "@react-three/fiber";
import { Environment, OrbitControls, PerspectiveCamera, Sparkles } from "@react-three/drei";
import { useMemo, useState } from "react";
import type { SkillNetworkSkill } from "../types";
import { generateSkillNodePositions } from "../utils/layout";
import { AvatarPlaceholder } from "./AvatarPlaceholder";
import { SkillConnectionLines } from "./SkillConnectionLines";
import { SkillInfoPanel } from "./SkillInfoPanel";
import { SkillNode } from "./SkillNode";

type SkillNetworkSceneProps = {
  skills: SkillNetworkSkill[];
  avatarLabel?: string;
  className?: string;
};

export function SkillNetworkScene({ skills, avatarLabel = "Student Avatar", className = "" }: SkillNetworkSceneProps) {
  const [hoveredSkill, setHoveredSkill] = useState<SkillNetworkSkill | null>(null);
  const [selectedSkill, setSelectedSkill] = useState<SkillNetworkSkill | null>(null);
  const positions = useMemo(() => generateSkillNodePositions(skills), [skills]);
  const positionById = useMemo(() => new Map(positions.map(item => [item.id, item.position])), [positions]);
  const learnedCount = skills.filter(skill => skill.type === "learned" || skill.progress >= 100).length;
  const missingCount = Math.max(0, skills.length - learnedCount);

  return (
    <section className={`skill-network-shell ${className}`.trim()} aria-label="3D Skill Nodes Network">
      <div className="skill-network-counts" aria-label="Skill category counts">
        <span>
          Learned Skills <strong>+{learnedCount}</strong>
        </span>
        <span>
          Missing Skills <strong>-{missingCount}</strong>
        </span>
      </div>
      <div className="skill-network-canvas">
        {skills.length ? (
          <Canvas dpr={[1, 1.8]} gl={{ antialias: true, alpha: true }} shadows>
            <PerspectiveCamera makeDefault position={[0, 0.9, 8.2]} fov={46} />
            <color attach="background" args={["#06101f"]} />
            <fog attach="fog" args={["#06101f", 8, 16]} />
            <ambientLight intensity={0.42} />
            <directionalLight position={[3.5, 4.5, 4]} intensity={1.7} color="#eefbff" />
            <pointLight position={[-3.8, -1.2, 2.8]} intensity={1.2} color="#20b486" />
            <pointLight position={[4, 2.6, -3.4]} intensity={1} color="#facc15" />
            <Sparkles count={58} scale={[8, 5.2, 5.8]} size={1.35} speed={0.28} color="#9bdcff" opacity={0.34} />
            <group name={avatarLabel}>
              <AvatarPlaceholder />
            </group>
            <SkillConnectionLines positions={positions} />
            {skills.map(skill => {
              const position = positionById.get(skill.id);
              if (!position) {
                return null;
              }

              return (
                <SkillNode
                  key={skill.id}
                  skill={skill}
                  position={position}
                  hovered={hoveredSkill?.id === skill.id}
                  selected={selectedSkill?.id === skill.id}
                  onHover={setHoveredSkill}
                  onSelect={setSelectedSkill}
                />
              );
            })}
            <OrbitControls enablePan={false} enableZoom={false} minPolarAngle={Math.PI * 0.22} maxPolarAngle={Math.PI * 0.78} rotateSpeed={0.45} />
            <Environment preset="city" />
          </Canvas>
        ) : (
          <div className="skill-network-empty">
            <strong>No skill data available</strong>
            <span>Pass Learned Skills and Missing Skills from the existing profile or roadmap state.</span>
          </div>
        )}
      </div>
      <SkillInfoPanel skill={selectedSkill} onClose={() => setSelectedSkill(null)} />
    </section>
  );
}
