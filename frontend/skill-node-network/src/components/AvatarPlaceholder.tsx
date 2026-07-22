import { Float } from "@react-three/drei";

export function AvatarPlaceholder() {
  return (
    <group position={[0, -0.35, 0]}>
      <Float speed={1.2} floatIntensity={0.08} rotationIntensity={0.05}>
        <group>
          <mesh position={[0, 1.3, 0]}>
            <sphereGeometry args={[0.36, 48, 48]} />
            <meshStandardMaterial color="#d8ecff" roughness={0.38} metalness={0.12} emissive="#214a9a" emissiveIntensity={0.08} />
          </mesh>
          <mesh position={[0, 0.58, 0]} scale={[0.58, 0.88, 0.32]}>
            <sphereGeometry args={[0.72, 48, 48]} />
            <meshStandardMaterial color="#284563" roughness={0.42} metalness={0.2} emissive="#20e7ff" emissiveIntensity={0.08} />
          </mesh>
          <mesh position={[0, 0.64, 0.26]} scale={[0.22, 0.64, 0.08]}>
            <sphereGeometry args={[0.5, 32, 32]} />
            <meshStandardMaterial color="#eefbff" roughness={0.36} metalness={0.08} emissive="#ffffff" emissiveIntensity={0.02} />
          </mesh>
          <mesh position={[0, -0.38, 0]} rotation={[Math.PI / 2, 0, 0]}>
            <ringGeometry args={[0.64, 1.18, 96]} />
            <meshBasicMaterial color="#74abff" transparent opacity={0.22} />
          </mesh>
          <mesh position={[0, 0.36, 0]} rotation={[Math.PI / 2, 0, 0]}>
            <ringGeometry args={[1.54, 1.56, 128]} />
            <meshBasicMaterial color="#20b486" transparent opacity={0.14} />
          </mesh>
          <pointLight color="#74abff" intensity={1.15} distance={4.2} position={[0, 1.25, 1.2]} />
        </group>
      </Float>
    </group>
  );
}
