import { Float, Html } from "@react-three/drei";
import { ThreeEvent, useFrame } from "@react-three/fiber";
import { useMemo, useRef } from "react";
import * as THREE from "three";
import type { SkillNetworkSkill } from "../types";
import { calculateSkillColor } from "../utils/skillData";

type SkillNodeProps = {
  skill: SkillNetworkSkill;
  position: [number, number, number];
  hovered: boolean;
  selected: boolean;
  onHover: (skill: SkillNetworkSkill | null) => void;
  onSelect: (skill: SkillNetworkSkill) => void;
};

export function SkillNode({ skill, position, hovered, selected, onHover, onSelect }: SkillNodeProps) {
  const groupRef = useRef<THREE.Group>(null);
  const orbRef = useRef<THREE.Mesh>(null);
  const colorState = calculateSkillColor(skill);
  const color = useMemo(() => new THREE.Color(colorState.color), [colorState.color]);
  const isActive = hovered || selected;
  const progressScale = 0.82 + Math.min(100, skill.progress) / 100 * 0.2;

  useFrame((_, delta) => {
    if (!groupRef.current || !orbRef.current) {
      return;
    }

    const target = isActive ? 1.34 : progressScale;
    const current = groupRef.current.scale.x;
    const next = THREE.MathUtils.lerp(current, target, Math.min(1, delta * 9));
    groupRef.current.scale.setScalar(next);
    orbRef.current.rotation.y += delta * (isActive ? 1.1 : 0.38);
  });

  function handlePointerOver(event: ThreeEvent<PointerEvent>) {
    event.stopPropagation();
    onHover(skill);
    document.body.style.cursor = "pointer";
  }

  function handlePointerOut(event: ThreeEvent<PointerEvent>) {
    event.stopPropagation();
    onHover(null);
    document.body.style.cursor = "";
  }

  function handleClick(event: ThreeEvent<MouseEvent>) {
    event.stopPropagation();
    onSelect(skill);
  }

  return (
    <Float speed={1.35 + skill.name.length * 0.01} floatIntensity={0.18} rotationIntensity={0.08}>
      <group position={position} ref={groupRef}>
        <mesh
          ref={orbRef}
          onPointerOver={handlePointerOver}
          onPointerOut={handlePointerOut}
          onClick={handleClick}
        >
          <sphereGeometry args={[0.18, 48, 48]} />
          <meshStandardMaterial
            color={color}
            emissive={color}
            emissiveIntensity={isActive ? 1.55 : 0.86}
            roughness={0.22}
            metalness={0.12}
          />
        </mesh>
        <mesh scale={isActive ? 1.88 : 1.45}>
          <sphereGeometry args={[0.21, 32, 32]} />
          <meshBasicMaterial color={color} transparent opacity={isActive ? 0.2 : 0.1} blending={THREE.AdditiveBlending} depthWrite={false} />
        </mesh>
        <pointLight color={color} intensity={isActive ? 1.05 : 0.5} distance={isActive ? 2.4 : 1.65} />
        {(hovered || selected) && (
          <Html center distanceFactor={7.5} position={[0, 0.42, 0]} className="skill-node-label-wrap">
            <span className={`skill-node-label ${selected ? "is-selected" : ""}`}>{skill.name}</span>
          </Html>
        )}
      </group>
    </Float>
  );
}
