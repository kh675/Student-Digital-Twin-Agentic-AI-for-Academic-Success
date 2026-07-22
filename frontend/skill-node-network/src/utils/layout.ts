import type { SkillNetworkSkill, SkillNodePosition } from "../types";

type ConnectionPair = [number, number];

export function generateSkillNodePositions(skills: SkillNetworkSkill[]): SkillNodePosition[] {
  const count = skills.length;
  const seed = hashString(skills.map(skill => skill.id).join("|"));
  const random = mulberry32(seed);
  const positions: SkillNodePosition[] = [];
  const minDistance = count > 24 ? 0.72 : count > 14 ? 0.86 : 1.02;
  const maxAttempts = 90;

  skills.forEach((skill, index) => {
    let candidate = balancedCandidate(index, count, random);
    let attempts = 0;

    while (attempts < maxAttempts && (isCenterBlocked(candidate) || isTooClose(candidate, positions, minDistance))) {
      candidate = balancedCandidate(index + attempts * 1.73, count + attempts * 0.37, random);
      attempts += 1;
    }

    positions.push({
      id: skill.id,
      position: candidate
    });
  });

  return positions;
}

export function generateConnectionPairs(positions: SkillNodePosition[]): ConnectionPair[] {
  const pairs = new Set<string>();

  positions.forEach((node, index) => {
    const neighbors = positions
      .map((other, otherIndex) => ({
        otherIndex,
        distance: distance(node.position, other.position)
      }))
      .filter(item => item.otherIndex !== index)
      .sort((a, b) => a.distance - b.distance)
      .slice(0, positions.length > 18 ? 2 : 3);

    neighbors.forEach(({ otherIndex }) => {
      const a = Math.min(index, otherIndex);
      const b = Math.max(index, otherIndex);
      pairs.add(`${a}:${b}`);
    });
  });

  return Array.from(pairs)
    .map(pair => pair.split(":").map(Number) as ConnectionPair)
    .filter(([a, b]) => Number.isFinite(a) && Number.isFinite(b));
}

function balancedCandidate(index: number, count: number, random: () => number): [number, number, number] {
  const goldenAngle = Math.PI * (3 - Math.sqrt(5));
  const layer = Math.floor(index % 4);
  const normalized = (index + 0.5) / Math.max(1, count);
  const inclination = Math.acos(1 - 2 * normalized);
  const azimuth = index * goldenAngle + layer * 0.68 + random() * 0.18;
  const radius = 2.45 + layer * 0.42 + (random() - 0.5) * 0.34;
  const horizontalStretch = 1.2 + (layer % 2) * 0.16;
  const verticalStretch = 0.82 + (layer % 3) * 0.08;
  const depthStretch = 0.95 + (layer % 2) * 0.22;
  const x = Math.sin(inclination) * Math.cos(azimuth) * radius * horizontalStretch;
  const y = Math.cos(inclination) * radius * verticalStretch + (random() - 0.5) * 0.42;
  const z = Math.sin(inclination) * Math.sin(azimuth) * radius * depthStretch + (random() - 0.5) * 0.62;

  return [round(x), round(y), round(z)];
}

function isCenterBlocked(position: [number, number, number]): boolean {
  const [x, y, z] = position;
  return Math.hypot(x * 1.1, y * 0.9, z * 1.1) < 2.1;
}

function isTooClose(candidate: [number, number, number], positions: SkillNodePosition[], minDistance: number): boolean {
  return positions.some(node => distance(candidate, node.position) < minDistance);
}

function distance(a: [number, number, number], b: [number, number, number]): number {
  return Math.hypot(a[0] - b[0], a[1] - b[1], a[2] - b[2]);
}

function round(value: number): number {
  return Math.round(value * 1000) / 1000;
}

function hashString(value: string): number {
  let hash = 2166136261;

  for (let index = 0; index < value.length; index += 1) {
    hash ^= value.charCodeAt(index);
    hash = Math.imul(hash, 16777619);
  }

  return hash >>> 0;
}

function mulberry32(seed: number): () => number {
  let value = seed || 1;

  return () => {
    value += 0x6d2b79f5;
    let next = value;
    next = Math.imul(next ^ (next >>> 15), next | 1);
    next ^= next + Math.imul(next ^ (next >>> 7), next | 61);
    return ((next ^ (next >>> 14)) >>> 0) / 4294967296;
  };
}
