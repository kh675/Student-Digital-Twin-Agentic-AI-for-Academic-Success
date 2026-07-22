import { Line } from "@react-three/drei";
import type { SkillNodePosition } from "../types";
import { generateConnectionPairs } from "../utils/layout";

type SkillConnectionLinesProps = {
  positions: SkillNodePosition[];
};

export function SkillConnectionLines({ positions }: SkillConnectionLinesProps) {
  const pairs = generateConnectionPairs(positions);

  return (
    <group>
      {pairs.map(([from, to]) => (
        <Line
          key={`${positions[from].id}-${positions[to].id}`}
          points={[positions[from].position, positions[to].position]}
          color="#9bdcff"
          lineWidth={0.55}
          transparent
          opacity={0.18}
          depthWrite={false}
        />
      ))}
    </group>
  );
}
