import {ThreeCanvas} from '@remotion/three';
import {useThree} from '@react-three/fiber';
import {useEffect, useMemo, useState} from 'react';
import {continueRender, delayRender, Easing, interpolate, staticFile, useCurrentFrame, useVideoConfig} from 'remotion';
import * as THREE from 'three';
import {RoomEnvironment} from 'three/examples/jsm/environments/RoomEnvironment.js';

// Produktaufnahme des Buchs nach Apple-Prinzipien: echtes Objekt mit Kanten und Seitenblock,
// weiches Studiolicht, Kontaktschatten, Reflexion nur aus der Umgebung, langsame Kamera, keine Effekte.
// Wird als eigene Komposition gerendert (--gl=swangle) und im Reel unter Text gelegt.

export type BookShotProps = {ctaSec: number};

const ease = Easing.bezier(0.33, 0, 0.15, 1);
const clamp = {extrapolateLeft: 'clamp', extrapolateRight: 'clamp'} as const;

const useTextures = (files: string[]) => {
  const [tex, setTex] = useState<THREE.Texture[] | null>(null);
  const [handle] = useState(() => delayRender('book textures'));
  useEffect(() => {
    const loader = new THREE.TextureLoader();
    Promise.all(files.map((f) => loader.loadAsync(staticFile(f)))).then((t) => {
      t.forEach((x) => {
        x.colorSpace = THREE.SRGBColorSpace;
        x.anisotropy = 8;
      });
      setTex(t);
      // continueRender erst nach dem ersten echten Bild (siehe Scene)
      (window as unknown as {__bookHandle?: number}).__bookHandle = handle;
    });
  }, []); // eslint-disable-line react-hooks/exhaustive-deps
  return tex;
};

const Scene: React.FC<{ctaSec: number}> = ({ctaSec}) => {
  const frame = useCurrentFrame();
  const {fps} = useVideoConfig();
  const {scene, gl, camera, advance} = useThree();
  const tex = useTextures(['book/cover.png', 'book/spine.png', 'book/pages_side.png', 'book/pages_top.png', 'book/back.png']);

  useEffect(() => {
    gl.toneMapping = THREE.ACESFilmicToneMapping;
    gl.toneMappingExposure = 1.0;
    gl.shadowMap.enabled = true;
    gl.shadowMap.type = THREE.PCFSoftShadowMap;
    const pmrem = new THREE.PMREMGenerator(gl);
    scene.environment = pmrem.fromScene(new RoomEnvironment(), 0.04).texture;
    scene.environmentIntensity = 0.22;
    scene.background = new THREE.Color('#050608');
    scene.fog = new THREE.Fog('#050608', 11, 20);
  }, [gl, scene]);

  const W = 1.48;
  const H = 2.1;
  const D = 0.085;
  const board = 0.006;

  const mats = useMemo(() => {
    if (!tex) return null;
    const [cover, spine, side, top, back] = tex;
    const coverMat = new THREE.MeshPhysicalMaterial({map: cover, roughness: 0.5, clearcoat: 0.35, clearcoatRoughness: 0.32});
    const darkEdge = new THREE.MeshStandardMaterial({color: '#0b0f14', roughness: 0.55});
    const spineMat = new THREE.MeshPhysicalMaterial({map: spine, roughness: 0.5, clearcoat: 0.3, clearcoatRoughness: 0.35});
    const backMat = new THREE.MeshPhysicalMaterial({map: back, roughness: 0.55, clearcoat: 0.25});
    const pageSide = new THREE.MeshStandardMaterial({map: side, roughness: 0.95});
    const pageTop = new THREE.MeshStandardMaterial({map: top, roughness: 0.95});
    return {coverMat, darkEdge, spineMat, backMat, pageSide, pageTop};
  }, [tex]);

  // ── Animation ──
  const t = frame / fps;
  const lightOn = interpolate(t, [0.1, 1.4], [0, 1], {...clamp, easing: ease});
  const cta = interpolate(t, [ctaSec - 0.2, ctaSec + 0.9], [0, 1], {...clamp, easing: Easing.bezier(0.65, 0, 0.35, 1)});
  const dolly = interpolate(t, [0, ctaSec + 4], [0, 1], {...clamp, easing: ease});
  const dist = interpolate(dolly, [0, 1], [12.6, 11.4]) + cta * 4.2;
  const ang = interpolate(dolly, [0, 1], [0.1, 0.03]);
  const camX = Math.sin(ang) * dist;
  const camZ = Math.cos(ang) * dist;
  const camY = 1.6 + cta * 0.3;
  const lookY = interpolate(cta, [0, 1], [0.7, -0.2]);
  camera.position.set(camX, camY, camZ);
  if (scene.fog instanceof THREE.Fog) {
    scene.fog.near = dist - 1.5;
    scene.fog.far = dist + 8.5;
  }
  camera.lookAt(0, lookY, 0);
  const rotY = interpolate(t, [0, ctaSec + 4], [-0.78, -0.5], clamp);

  useEffect(() => {
    if (!mats) return;
    advance(performance.now());
    const w = window as unknown as {__bookHandle?: number};
    if (w.__bookHandle !== undefined) {
      const h = w.__bookHandle;
      w.__bookHandle = undefined;
      requestAnimationFrame(() => {
        advance(performance.now());
        continueRender(h);
      });
    }
  });

  if (!mats) return null;
  return (
    <>
      {/* Hauptlicht: weiche Studio-Softbox schräg oben links */}
      <spotLight position={[-3.2, 5.2, 3.0]} angle={0.42} penumbra={1} intensity={95 * lightOn} decay={2} color="#fff6ec"
        castShadow shadow-mapSize-width={2048} shadow-mapSize-height={2048} shadow-radius={12} shadow-bias={-0.0004} />
      {/* Kante: kühles Gegenlicht hinten rechts, trennt das Buch vom Schwarz */}
      <spotLight position={[3.2, 3.0, -2.8]} angle={0.6} penumbra={1} intensity={40 * lightOn} decay={2} color="#cfe6ff" />
      <ambientLight intensity={0.04} />
      {/* Boden: dunkel, nimmt den weichen Kontaktschatten auf */}
      <mesh rotation={[-Math.PI / 2, 0, 0]} receiveShadow>
        <planeGeometry args={[40, 40]} />
        <meshStandardMaterial color="#07090b" roughness={0.75} metalness={0} />
      </mesh>
      <group position={[0, H / 2 + 0.001, 0]} rotation={[0, rotY, 0]}>
        {/* Buchblock (leicht eingerückt) */}
        <mesh castShadow receiveShadow>
          <boxGeometry args={[W - 0.03, H - 0.03, D - board * 2]} />
          <primitive object={mats.pageSide} attach="material-0" />
          <primitive object={mats.darkEdge} attach="material-1" />
          <primitive object={mats.pageTop} attach="material-2" />
          <primitive object={mats.pageTop} attach="material-3" />
          <primitive object={mats.pageSide} attach="material-4" />
          <primitive object={mats.pageSide} attach="material-5" />
        </mesh>
        {/* Vorderer Umschlag */}
        <mesh position={[0, 0, D / 2 - board / 2]} castShadow receiveShadow>
          <boxGeometry args={[W, H, board]} />
          <primitive object={mats.darkEdge} attach="material-0" />
          <primitive object={mats.darkEdge} attach="material-1" />
          <primitive object={mats.darkEdge} attach="material-2" />
          <primitive object={mats.darkEdge} attach="material-3" />
          <primitive object={mats.coverMat} attach="material-4" />
          <primitive object={mats.darkEdge} attach="material-5" />
        </mesh>
        {/* Hinterer Umschlag */}
        <mesh position={[0, 0, -D / 2 + board / 2]} castShadow receiveShadow>
          <boxGeometry args={[W, H, board]} />
          <primitive object={mats.darkEdge} attach="material-0" />
          <primitive object={mats.darkEdge} attach="material-1" />
          <primitive object={mats.darkEdge} attach="material-2" />
          <primitive object={mats.darkEdge} attach="material-3" />
          <primitive object={mats.darkEdge} attach="material-4" />
          <primitive object={mats.backMat} attach="material-5" />
        </mesh>
        {/* Buchrücken */}
        <mesh position={[-W / 2 + board / 2, 0, 0]} castShadow receiveShadow>
          <boxGeometry args={[board, H, D]} />
          <primitive object={mats.darkEdge} attach="material-0" />
          <primitive object={mats.spineMat} attach="material-1" />
          <primitive object={mats.darkEdge} attach="material-2" />
          <primitive object={mats.darkEdge} attach="material-3" />
          <primitive object={mats.darkEdge} attach="material-4" />
          <primitive object={mats.darkEdge} attach="material-5" />
        </mesh>
      </group>
    </>
  );
};

export const BookShot: React.FC<BookShotProps> = ({ctaSec}) => {
  const {width, height} = useVideoConfig();
  return (
    <ThreeCanvas width={width} height={height} camera={{fov: 22, near: 0.1, far: 80, position: [1.2, 1.6, 12.6]}} shadows>
      <Scene ctaSec={ctaSec} />
    </ThreeCanvas>
  );
};
