/**
 * Three.js scene of the LX6 rig. Loaded on demand by RigExplorer: never import it
 * statically, three weighs about 170 KB gzipped.
 *
 * The model comes from scripts/rig-3d. It uses millimetres, x forward, y left, z up;
 * glTF turns that into metres with y up, hence the `at()` helper. Moving parts are
 * separate nodes with their origin on their real axis (tree in the README there).
 */
import {
  ACESFilmicToneMapping,
  AmbientLight,
  Box3,
  BufferGeometry,
  DirectionalLight,
  InstancedMesh,
  type Material,
  MathUtils,
  Matrix4,
  Mesh,
  MeshStandardMaterial,
  PerspectiveCamera,
  PMREMGenerator,
  Scene,
  Spherical,
  Texture,
  TextureLoader,
  Vector3,
  WebGLRenderer,
} from "three";
import { OrbitControls } from "three/addons/controls/OrbitControls.js";
import { RoomEnvironment } from "three/addons/environments/RoomEnvironment.js";
import { DRACOLoader } from "three/addons/loaders/DRACOLoader.js";
import { GLTFLoader } from "three/addons/loaders/GLTFLoader.js";

/** Rig coordinates in metres (forward, left, up) to three's y-up space. */
const at = (forward: number, left: number, up: number) => new Vector3(forward, up, -left);

const VIEWS = {
  rig: { eye: at(-10.6, -13.2, 3.9), target: at(0.35, 0, 4.15) },
  mast: { eye: at(6.6, -5.4, 5.6), target: at(1.6, 0.15, 5.3) },
  head: { eye: at(4.9, -2.7, 4.7), target: at(1.95, 0.12, 4.15) },
  cage: { eye: at(6.7, -1.9, 2.4), target: at(1.9, 0.1, 1.6) },
  console: { eye: at(-0.7, -4.7, 2.3), target: at(1.0, -1.15, 1.15) },
  clamps: { eye: at(3.3, -2.7, 1.35), target: at(2, 0, 0.5) },
  crawler: { eye: at(-2.4, -5.6, 1.2), target: at(-0.1, -0.7, 0.7) },
};
export type RigView = keyof typeof VIEWS;

// Where the phone stood for each site photo, solved by scripts/rig-3d/photo_pose.py, and
// how far down the head was. The photos themselves are in RigExplorer.
const PHOTOS = {
  rig: {
    eye: at(-2.582, -2.83, 1.706),
    target: at(-0.066, -0.632, 2.336),
    lens: { fov: 88.3, roll: MathUtils.degToRad(1.43) },
    travel: 0,
  },
  cage: {
    eye: at(5.603, 1.285, 1.682),
    target: at(2.18, 0.21, 1.971),
    lens: { fov: 56.6, roll: MathUtils.degToRad(2.86) },
    travel: 1.9,
  },
};
export type PhotoView = keyof typeof PHOTOS;
/** Photos are 4:3, as tall as the stage: cropped on the sides, or flush right if it is wider. */
const PHOTO_ASPECT = 4 / 3;

// ── Scroll tour ─────────────────────────────────────────────────────────────
// Time runs in chapters: 0 intro, 1 on site, 2 mast, 3 cage, 4 free exploration.
type Track<T> = [first: [at: number, value: T], ...rest: [at: number, value: T][]];
type Stop = { view: RigView; turn?: number } | { photo: PhotoView; zoom: number };

// Once on a photo the lens keeps closing in, photo and model together: nothing ever stops.
const ZOOM = 1.12;
const CAMERA: Track<Stop> = [
  [-0.7, { view: "rig", turn: -0.7 }],
  [0, { view: "rig" }],
  [0.6, { photo: "rig", zoom: 1 }],
  [1.3, { photo: "rig", zoom: ZOOM }],
  [1.8, { view: "mast" }],
  [2.12, { view: "mast" }],
  [2.65, { photo: "cage", zoom: 1 }],
  [3.32, { photo: "cage", zoom: ZOOM }],
  [3.9, { view: "rig" }],
];
const TRAVEL: Track<number> = [
  [1.65, 0],
  [2.45, PHOTOS.cage.travel],
  [3.34, PHOTOS.cage.travel],
  [3.85, 0],
];
// The real site comes up behind the model, then the model gives way to the real rig.
const BACKDROP: Track<number> = [
  [0.56, 0], [0.72, 1], [1.24, 1], [1.36, 0],
  [2.61, 0], [2.77, 1], [3.26, 1], [3.38, 0],
];
const MODEL: Track<number> = [
  [0.72, 1], [0.9, 0], [1.08, 0], [1.24, 1],
  [2.77, 1], [2.95, 0], [3.1, 0], [3.26, 1],
];
const TOUR_END = 3.92; // from here the visitor holds the camera

/** The two keys around `t`, and how far between them. */
const around = <T>(track: Track<T>, t: number): [T, T, number] => {
  let last = track[0];
  for (const key of track) {
    if (key[0] > t) {
      return [last[1], key[1], key === last ? 0 : (t - last[0]) / (key[0] - last[0])];
    }
    last = key;
  }
  return [last[1], last[1], 0];
};
const sample = (track: Track<number>, t: number) => MathUtils.lerp(...around(track, t));

// Cable chain, same figures as CHAIN in scripts/rig-3d/rig.py, in metres.
const CHAIN = { x: 1.797, r: 0.282, fixed: 4.65, moving: 5.4, apex: 6.49 };
const CHAIN_LENGTH =
  CHAIN.apex - CHAIN.fixed + Math.PI * CHAIN.r + (CHAIN.apex - CHAIN.moving);

const STROKE = 2.1; // head travel shown, out of the 4 m stroke: stops above the clamps
const FEED_DOWN = 0.16; // m/s
const FEED_UP = 0.52; // m/s, the data sheet's fast feed
const ROD_SPEED = 5.5; // rad/s, about 52 rpm: lowest gear on the data sheet
const MIN_EYE_HEIGHT = 0.45;
const FOV = 34;

export type RigScene = {
  focus: (view: RigView) => void;
  /** Stand where the photo was taken, then fade into it. */
  focusPhoto: (view: PhotoView) => void;
  setDrilling: (on: boolean) => void;
  /** Scroll position in the tour, in chapters. Never called: free exploration only. */
  setTour: (chapter: number) => void;
  dispose: () => void;
};

type Options = {
  reducedMotion: boolean;
  /** Images under the canvas, filled in once mounted. The scene drives their opacity. */
  photos: Partial<Record<PhotoView, HTMLImageElement>>;
  /** Horizontal object-position of each photo, 0 to 1. */
  focusX: Record<PhotoView, number>;
  /** The visitor turned the rig by hand while a photo was up. */
  onLeavePhoto: () => void;
  /** The tour hands the camera over to the visitor, or takes it back. */
  onFree: (free: boolean) => void;
};

/** Half the picture height one metre away: pictures scale with it when the lens zooms. */
const halfHeight = (fov: number) => Math.tan(MathUtils.degToRad(fov / 2));
const ease = (t: number) => (t < 0.5 ? 4 * t ** 3 : 1 - (-2 * t + 2) ** 3 / 2);

export async function createRigScene(
  canvas: HTMLCanvasElement,
  { reducedMotion, photos, focusX, onLeavePhoto, onFree }: Options,
): Promise<RigScene> {
  const renderer = new WebGLRenderer({ canvas, antialias: true, alpha: true });
  renderer.toneMapping = ACESFilmicToneMapping;
  renderer.toneMappingExposure = 1.05;
  renderer.shadowMap.enabled = true;
  renderer.shadowMap.autoUpdate = false;

  const scene = new Scene();
  const pmrem = new PMREMGenerator(renderer);
  const environment = pmrem.fromScene(new RoomEnvironment(), 0.03).texture;
  pmrem.dispose();
  scene.environment = environment;
  scene.environmentIntensity = 0.42;
  scene.add(new AmbientLight(0xffffff, 0.12));

  // Site floodlight as the key, cool sky glow behind.
  const key = new DirectionalLight(0xfff0dc, 3.1);
  key.position.copy(at(-5.5, -7, 10.5));
  key.target.position.copy(at(0, 0, 1.5));
  key.castShadow = true;
  key.shadow.mapSize.set(2048, 2048);
  key.shadow.bias = -0.0004;
  key.shadow.normalBias = 0.02;
  key.shadow.radius = 4;
  Object.assign(key.shadow.camera, { left: -8, right: 8, top: 8, bottom: -7, near: 1, far: 28 });
  const rim = new DirectionalLight(0xa9c4ff, 1.1);
  rim.position.copy(at(-3.5, 9.5, 5)); // off the camera axis: no glare on the wet ground
  scene.add(key, key.target, rim);

  const camera = new PerspectiveCamera(FOV, 1, 0.3, 80);
  const controls = new OrbitControls(camera, canvas);
  controls.enablePan = false;
  controls.enableDamping = !reducedMotion;
  controls.minDistance = 2;
  controls.maxDistance = 24;
  canvas.style.touchAction = "pan-y"; // a vertical swipe keeps scrolling the page

  const abort = new AbortController();
  // Plain wheel scrolls the page; pinch (sent as ctrl + wheel) zooms the rig.
  canvas.addEventListener(
    "wheel",
    (e) => {
      if (!e.ctrlKey && !e.metaKey) e.stopImmediatePropagation();
    },
    { capture: true, signal: abort.signal },
  );

  // Both loaders are set up for the site CSP: Draco in plain JS (no WebAssembly), and
  // embedded textures through <img> (GLTFLoader's default is fetch(blob:), refused).
  const draco = new DRACOLoader().setDecoderConfig({ type: "js" });
  const loader = new GLTFLoader().setDRACOLoader(draco).register((parser) => {
    parser.textureLoader = new TextureLoader(parser.options.manager);
    return { name: "csp-textures" };
  });
  const model = (await loader.loadAsync("/models/lx6.glb")).scene;
  draco.dispose();
  scene.add(model);
  model.updateMatrixWorld(true);

  const part = (name: string) => {
    const node = model.getObjectByName(name);
    if (!node) throw new Error(`"${name}" is missing from lx6.glb`);
    return node;
  };
  const mast = part("mast");
  const head = part("rotary_head");
  const rods = part("rod_string"); // child of the head: follows it, turns on its own axis
  const headRest = head.position.y;

  let beacon: MeshStandardMaterial | undefined;
  model.traverse((o) => {
    if (!(o instanceof Mesh)) return;
    const material = o.material as MeshStandardMaterial;
    o.castShadow = material.name !== "ground" && material.name !== "beacon";
    o.receiveShadow = true;
    if (material.map) material.map.anisotropy = 8;
    if (material.name === "perf") {
      // Perforated sheet: cut-out rather than blended, so both walls sort correctly.
      material.transparent = false;
      material.alphaTest = 0.5;
      material.alphaToCoverage = true;
      material.depthWrite = true;
    } else if (material.name === "ground") {
      material.depthWrite = true;
      // Own map: scene.environmentIntensity would override envMapIntensity.
      material.envMap = environment;
      material.envMapIntensity = 0.2;
      o.renderOrder = -1;
    } else if (material.name === "beacon") {
      beacon = material;
    }
  });

  // The modelled site: gives way to the real one when a photo comes up behind the rig, and
  // to the camera when an object ends up between it and the rig.
  const decor = ["ground", "sandbags", "fence_red", "fence_blue", "water_tank", "drum", "rod_trestles"].map(
    (name) => {
      const node = part(name);
      const materials: MeshStandardMaterial[] = [];
      node.traverse((o) => {
        if (!(o instanceof Mesh)) return;
        const own = (o.material as MeshStandardMaterial).clone();
        own.transparent = true;
        o.material = own;
        materials.push(own);
      });
      return { node, materials, box: new Box3().setFromObject(node), isGround: name === "ground" };
    },
  );

  // The file holds one node per chain link, all sharing a mesh: draw them as instances.
  const linkNodes = mast.children.filter((o) => o.name.startsWith("chain_link_"));
  const toMast = mast.matrixWorld.clone().invert();
  const links: InstancedMesh[] = [];
  linkNodes[0]?.traverse((o) => {
    if (!(o instanceof Mesh)) return;
    const chain = new InstancedMesh(o.geometry, o.material as Material, linkNodes.length);
    chain.castShadow = chain.receiveShadow = true;
    chain.frustumCulled = false;
    links.push(chain);
  });
  mast.remove(...linkNodes);
  mast.add(...links);

  const frame = new Matrix4();
  const turn = new Matrix4();
  /** Lower the head by `d` metres and lay the chain links along the loop. */
  const setTravel = (d: number) => {
    head.position.y = headRest - d;
    const apex = CHAIN.apex - d / 2;
    const rise = apex - CHAIN.fixed;
    const bend = Math.PI * CHAIN.r;
    for (let k = 0; k < linkNodes.length; k++) {
      const s = ((k + 0.5) * CHAIN_LENGTH) / linkNodes.length;
      const a = MathUtils.clamp((s - rise) / CHAIN.r, 0, Math.PI);
      const x = CHAIN.x - CHAIN.r * Math.cos(a);
      const y =
        s < rise ? CHAIN.fixed + s : apex + CHAIN.r * Math.sin(a) - Math.max(0, s - rise - bend);
      frame.makeTranslation(x, y, 0).multiply(turn.makeRotationZ(-a)).premultiply(toMast);
      for (const chain of links) chain.setMatrixAt(k, frame);
    }
    for (const chain of links) chain.instanceMatrix.needsUpdate = true;
    renderer.shadowMap.needsUpdate = true;
  };
  setTravel(0);

  let drilling = false;
  let travel = 0;

  // ── Camera ────────────────────────────────────────────────────────────────
  // `shift` slides the picture sideways (in canvas widths), `roll` tilts it: only the
  // photo needs them, to land exactly on the shot.
  type Lens = { fov: number; roll: number; shift: number };
  type Pose = Lens & { target: Vector3; offset: Spherical };
  /** From one pose to the other, the shortest way round. */
  const between = (from: Pose, to: Pose, k: number): Pose => {
    const turn = to.offset.theta - from.offset.theta;
    const theta = turn - Math.round(turn / (2 * Math.PI)) * 2 * Math.PI;
    return {
      target: from.target.clone().lerp(to.target, k),
      offset: new Spherical(
        MathUtils.lerp(from.offset.radius, to.offset.radius, k),
        MathUtils.lerp(from.offset.phi, to.offset.phi, k),
        from.offset.theta + theta * k,
      ),
      fov: MathUtils.lerp(from.fov, to.fov, k),
      roll: MathUtils.lerp(from.roll, to.roll, k),
      shift: MathUtils.lerp(from.shift, to.shift, k),
    };
  };
  let lens: Lens = { fov: FOV, roll: 0, shift: 0 };
  const photoPose = (photo: PhotoView, zoom = 1): Pose => {
    const { eye, target, lens } = PHOTOS[photo];
    const fov = MathUtils.radToDeg(2 * Math.atan(halfHeight(lens.fov) / zoom));
    const offset = new Spherical().setFromVector3(eye.clone().sub(target));
    const width = PHOTO_ASPECT / camera.aspect;
    const left = width > 1 ? (1 - width) * focusX[photo] : 1 - width;
    return { target: target.clone(), offset, roll: lens.roll, fov, shift: 0.5 - left - width / 2 };
  };
  const pose = (view: RigView): Pose => {
    const { eye, target } = VIEWS[view];
    const offset = new Spherical().setFromVector3(eye.clone().sub(target));
    // Narrow canvases: step back so the subject still fits across.
    offset.radius *= Math.max(1, (view === "rig" ? 0.62 : 0.95) / camera.aspect);
    return { target: target.clone(), offset, fov: FOV, roll: 0, shift: 0 };
  };
  const apply = ({ target, offset, fov, roll, shift }: Pose) => {
    controls.target.copy(target);
    camera.position.setFromSpherical(offset).add(target);
    lens = { fov, roll, shift };
    camera.fov = fov;
    const { clientWidth: w, clientHeight: h } = canvas;
    camera.setViewOffset(w, h, shift * w, 0, w, h);
  };

  const current = (): Pose => ({
    ...lens,
    target: controls.target.clone(),
    offset: new Spherical().setFromVector3(camera.position.clone().sub(controls.target)),
  });
  const stopPose = (stop: Stop): Pose => {
    if ("photo" in stop) return photoPose(stop.photo, stop.zoom);
    const to = pose(stop.view);
    to.offset.theta += stop.turn ?? 0;
    return to;
  };
  const tourPose = (t: number): Pose => {
    const [from, to, k] = around(CAMERA, t);
    // The slow zoom on a photo is linear, camera moves ease in and out.
    const still = "photo" in from && "photo" in to;
    return between(stopPose(from), stopPose(to), still ? k : ease(k));
  };

  // Free exploration: a move to a view, on request.
  let view: RigView = "rig";
  let photo: PhotoView | undefined;
  let parked = false; // head lowered to match a photo
  let move: { from: Pose; to: Pose; start: number; ms: number } | undefined;
  let glide: { from: number; to: number } | undefined; // head travel during the move
  const goTo = (to: Pose, ms: number, travelTo = travel) => {
    glide = travelTo === travel ? undefined : { from: travel, to: travelTo };
    if (reducedMotion) {
      apply(to);
      if (glide && !drilling) setTravel((travel = travelTo));
      invalidate();
      return;
    }
    move = { from: current(), to, start: performance.now(), ms };
    controls.enabled = false;
    invalidate();
  };

  // ── Photo under the model ─────────────────────────────────────────────────
  type Mix = { backdrop: number; model: number };
  let mix: Mix = { backdrop: 0, model: 1 };
  let mixed: PhotoView = "rig";
  let fade: { from: Mix; on: boolean; start: number } | undefined;
  const fadeTo = (on: boolean) => {
    if (reducedMotion) mix = on ? { backdrop: 1, model: 0 } : { backdrop: 0, model: 1 };
    else fade = { from: mix, on, start: performance.now() };
    invalidate();
  };
  const ramp = (from: number, to: number, time: number, start: number, ms: number) =>
    MathUtils.lerp(from, to, MathUtils.clamp((time - start) / ms, 0, 1));
  /** True while fading. In: the site as the 1.4 s move lands, then the rig. Out: at once. */
  const stepFade = (now: number) => {
    if (!fade) return false;
    const { from, on, start } = fade;
    const time = now - start;
    mix = on
      ? { backdrop: ramp(from.backdrop, 1, time, 1150, 350), model: ramp(from.model, 0, time, 1500, 500) }
      : { backdrop: ramp(from.backdrop, 0, time, 120, 230), model: ramp(from.model, 1, time, 0, 200) };
    if (time > 2000 || (!on && time > 350)) fade = undefined;
    return true;
  };
  /** Lay the photo under the canvas, scaled with the lens. Returns the backdrop's opacity. */
  const paint = () => {
    const image = photos[mixed];
    const { backdrop, model } = image?.complete && image.naturalWidth ? mix : { backdrop: 0, model: 1 };
    canvas.style.opacity = String(model);
    for (const other of Object.values(photos)) if (other !== image) other.style.opacity = "0";
    if (image) {
      const zoom = halfHeight(PHOTOS[mixed].lens.fov) / halfHeight(camera.fov);
      const hidden = canvas.clientWidth - image.clientWidth; // stage left of the photo
      image.style.opacity = String(backdrop);
      image.style.transformOrigin = `${(0.5 - lens.shift) * canvas.clientWidth - hidden}px 50%`;
      image.style.transform = `scale(${Math.max(1, zoom)})`;
    }
    return backdrop;
  };

  // ── Tour: the scroll holds the camera ─────────────────────────────────────
  let tour: { goal: number; shown: number } | undefined;
  let free = true;
  // From wherever the camera stands back onto the path, after a jump or a free look around.
  let hand: { pose: Pose; travel: number; mix: Mix; start: number } | undefined;
  const HAND_MS = 800;
  const setFree = (on: boolean) => {
    free = on;
    controls.enabled = on;
    onFree(on);
  };
  const rejoin = (t: number) => {
    hand = { pose: current(), travel, mix, start: performance.now() };
    move = glide = fade = undefined;
    tour = { goal: t, shown: t };
  };
  /** True while still catching up with the scroll. */
  const stepTour = (now: number, dt: number) => {
    if (!tour) return false;
    // A mouse wheel moves by steps: ease towards the scroll position.
    tour.shown = MathUtils.damp(tour.shown, tour.goal, 8, dt);
    const settled = Math.abs(tour.goal - tour.shown) < 0.0005;
    if (settled) tour.shown = tour.goal;
    const t = tour.shown;
    let to = tourPose(t);
    let depth = sample(TRAVEL, t);
    const shot = t < 2 ? "rig" : "cage";
    mix = { backdrop: sample(BACKDROP, t), model: sample(MODEL, t) };
    if (hand) {
      const time = Math.min(1, (now - hand.start) / HAND_MS);
      const k = ease(time);
      to = between(hand.pose, to, k);
      depth = MathUtils.lerp(hand.travel, depth, k);
      // Drop the photo it left, bring up the one it lands on.
      const out = Math.max(0, 1 - time * 4);
      const back = Math.max(0, time * 4 - 3);
      if (out === 0) mixed = shot;
      mix = {
        backdrop: hand.mix.backdrop * out + mix.backdrop * back,
        model: 1 - (1 - hand.mix.model) * out - (1 - mix.model) * back,
      };
      if (time === 1) hand = undefined;
    } else {
      mixed = shot;
    }
    apply(to);
    if (depth !== travel) setTravel((travel = depth));
    if (t >= TOUR_END && !hand) {
      view = "rig";
      setFree(true);
    }
    return !settled || hand !== undefined;
  };

  // ── Loop: draws only while something moves ────────────────────────────────
  let raf = 0;
  let last = 0;
  let feeding = 1;
  let visible = true;
  const invalidate = () => {
    if (!raf && visible) raf = requestAnimationFrame(tick);
  };
  const tick = (now: number) => {
    raf = 0;
    const dt = Math.min(0.05, last ? (now - last) / 1000 : 0);
    last = now;
    let busy = false;
    if (!free && stepTour(now, dt)) busy = true;
    if (move) {
      const k = Math.min(1, (now - move.start) / move.ms);
      apply(between(move.from, move.to, ease(k)));
      if (glide && !drilling) setTravel((travel = MathUtils.lerp(glide.from, glide.to, ease(k))));
      if (k === 1) {
        move = undefined;
        controls.enabled = true;
      }
      busy = true;
    }
    if (stepFade(now)) busy = true;
    if (drilling) {
      travel += (feeding > 0 ? FEED_DOWN : -FEED_UP) * dt;
      if (travel >= STROKE) feeding = -1;
      if (travel <= 0) feeding = 1;
      travel = MathUtils.clamp(travel, 0, STROKE);
      if (feeding > 0) rods.rotation.y -= ROD_SPEED * dt;
      setTravel(travel);
      busy = true;
    }
    if (beacon) beacon.emissiveIntensity = drilling ? 0.6 + 2.6 * Math.max(0, Math.sin(now / 160)) : 0.35;
    // Never let the camera sink below the ground.
    const reach = camera.position.distanceTo(controls.target);
    controls.maxPolarAngle = Math.acos(
      MathUtils.clamp((MIN_EYE_HEIGHT - controls.target.y) / reach, -1, 1),
    );
    if (free && !move && controls.update()) busy = true;
    camera.lookAt(controls.target);
    camera.rotateZ(lens.roll);
    const site = 1 - paint();
    for (const { node, materials, box, isGround } of decor) {
      const clear = isGround ? 1 : MathUtils.smoothstep(box.distanceToPoint(camera.position), 1.6, 2.8);
      // The ground stays drawn at zero: it still hides the rods below it.
      node.visible = isGround || clear * site > 0;
      for (const material of materials) material.opacity = clear * site;
    }
    renderer.render(scene, camera);
    if (busy) invalidate();
    else last = 0;
  };
  controls.addEventListener("change", invalidate);
  let held = false;
  controls.addEventListener("start", () => (held = true));
  controls.addEventListener("end", () => (held = false));
  controls.addEventListener("change", () => {
    if (!held || !photo) return;
    photo = undefined;
    fadeTo(false);
    onLeavePhoto();
  });

  const resize = () => {
    const { clientWidth: w, clientHeight: h } = canvas;
    if (!w || !h) return;
    renderer.setPixelRatio(Math.min(window.devicePixelRatio, 2));
    renderer.setSize(w, h, false);
    camera.aspect = w / h;
    camera.updateProjectionMatrix();
    if (free && !move) apply(photo ? photoPose(photo) : pose(view));
    invalidate();
  };
  const sizes = new ResizeObserver(resize);
  sizes.observe(canvas);
  const sight = new IntersectionObserver(([entry]) => {
    visible = entry?.isIntersecting ?? true;
    last = 0;
    invalidate();
  });
  sight.observe(canvas);

  resize();
  if (!reducedMotion) {
    // Quarter-turn arrival: shows at a glance that the rig can be turned.
    const start = pose("rig");
    start.offset.theta -= 0.7;
    apply(start);
    goTo(pose("rig"), 2200);
  }

  return {
    focus(next) {
      if (!free) {
        rejoin(4);
        hand = undefined;
        parked = true;
        setFree(true);
      }
      goTo(pose(next), 1400, parked ? 0 : undefined); // the head goes back up
      view = next;
      if (photo || mix.backdrop > 0) fadeTo(false);
      photo = undefined;
      parked = false;
    },
    focusPhoto(next) {
      drilling = false;
      goTo(photoPose(next), 1400, PHOTOS[next].travel);
      photo = mixed = next;
      parked = PHOTOS[next].travel > 0;
      fadeTo(true);
    },
    setTour(chapter) {
      if (!tour) {
        tour = { goal: chapter, shown: chapter };
        move = undefined; // no arrival: the scroll does it
        setFree(false);
      } else if (free) {
        if (chapter >= TOUR_END) return;
        drilling = parked = false;
        photo = undefined;
        rejoin(chapter);
        setFree(false);
      } else if (Math.abs(chapter - tour.shown) > 1.2) {
        rejoin(chapter);
      }
      tour.goal = chapter;
      invalidate();
    },
    setDrilling(on) {
      drilling = on;
      last = 0;
      invalidate();
    },
    dispose() {
      cancelAnimationFrame(raf);
      abort.abort();
      sizes.disconnect();
      sight.disconnect();
      controls.dispose();
      const drop = (m: Material) => {
        for (const v of Object.values(m)) if (v instanceof Texture) v.dispose();
        m.dispose();
      };
      scene.traverse((o) => {
        if (!(o instanceof Mesh)) return;
        (o.geometry as BufferGeometry).dispose();
        [o.material as Material | Material[]].flat().forEach(drop);
      });
      environment.dispose();
      renderer.dispose();
    },
  };
}
