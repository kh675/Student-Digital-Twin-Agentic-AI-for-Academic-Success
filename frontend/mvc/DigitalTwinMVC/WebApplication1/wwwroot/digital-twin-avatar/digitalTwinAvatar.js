const DEFAULT_STUDENT_DATA = {
  profile: {
    name: "Ahmed Ali",
    department: "Computer Science",
    careerGoal: "Data Scientist",
    direction: "Not provided",
    gpa: 3.45
  },
  readiness: {
    overall: 76
  },
  appearance: {
    gender: "male",
    hairColor: "black",
    hairStyle: "short",
    height: "tall",
    bodyType: "average",
    skinTone: "medium",
    glasses: true,
    beard: false,
    outfitStyle: "academic",
    outfitColor: "auto"
  },
  skills: [],
  meshyAvatar: null
};

const PREVIEW_SKILL_NODES = [
  {
    name: "Python",
    progress: 100,
    status: "Learned",
    tasks: ["Profile preview: submitted as a learned skill."]
  },
  {
    name: "SQL",
    progress: 0,
    status: "Missing",
    tasks: ["Roadmap preview: practice joins and grouped queries."]
  },
  {
    name: "Data Visualization",
    progress: 42,
    status: "Missing",
    tasks: ["Roadmap preview: build a dashboard from a dataset."]
  },
  {
    name: "Machine Learning",
    progress: 72,
    status: "Missing",
    tasks: ["Roadmap preview: train and evaluate a baseline model."]
  },
  {
    name: "Communication",
    progress: 100,
    status: "Learned",
    tasks: ["Profile preview: submitted as a learned soft skill."]
  }
];

const SKILL_NODE_SLOTS = [
  { x: -0.82, y: -0.34, z: 0.18 },
  { x: 0.82, y: -0.28, z: -0.14 },
  { x: -0.72, y: 0.26, z: -0.2 },
  { x: 0.74, y: 0.3, z: 0.2 },
  { x: -0.36, y: -0.74, z: 0.34 },
  { x: 0.38, y: -0.7, z: -0.28 },
  { x: -0.34, y: 0.72, z: -0.16 },
  { x: 0.36, y: 0.72, z: 0.28 },
  { x: -0.98, y: -0.02, z: 0.08 },
  { x: 0.98, y: 0.04, z: -0.06 },
  { x: -0.9, y: 0.56, z: 0.28 },
  { x: 0.9, y: 0.54, z: -0.24 },
  { x: -0.62, y: -0.58, z: -0.32 },
  { x: 0.62, y: -0.56, z: 0.34 },
  { x: -0.18, y: -0.86, z: 0.08 },
  { x: 0.2, y: 0.84, z: -0.08 },
  { x: -1.0, y: -0.62, z: 0.24 },
  { x: 1.0, y: -0.6, z: -0.22 },
  { x: -1.0, y: 0.74, z: -0.16 },
  { x: 1.0, y: 0.72, z: 0.16 },
  { x: -0.58, y: 0.02, z: 0.44 },
  { x: 0.58, y: -0.02, z: -0.44 },
  { x: -0.42, y: 0.52, z: 0.3 },
  { x: 0.44, y: -0.5, z: -0.3 },
  { x: -0.82, y: -0.82, z: -0.08 },
  { x: 0.82, y: -0.8, z: 0.1 },
  { x: -0.78, y: 0.86, z: 0.12 },
  { x: 0.8, y: 0.86, z: -0.1 },
  { x: -1.04, y: -0.36, z: -0.3 },
  { x: 1.04, y: -0.34, z: 0.3 },
  { x: -1.04, y: 0.34, z: 0.34 },
  { x: 1.04, y: 0.36, z: -0.34 },
  { x: -0.52, y: -0.86, z: -0.42 },
  { x: 0.54, y: -0.86, z: 0.42 },
  { x: -0.52, y: 0.86, z: 0.38 },
  { x: 0.54, y: 0.86, z: -0.38 },
  { x: -0.18, y: -0.58, z: 0.48 },
  { x: 0.18, y: -0.6, z: -0.48 },
  { x: -0.18, y: 0.6, z: -0.34 },
  { x: 0.18, y: 0.58, z: 0.34 },
  { x: -0.74, y: -0.16, z: 0.5 },
  { x: 0.74, y: -0.14, z: -0.5 },
  { x: -0.74, y: 0.16, z: -0.48 },
  { x: 0.74, y: 0.14, z: 0.48 },
  { x: -0.34, y: -0.28, z: 0.64 },
  { x: 0.34, y: -0.26, z: -0.64 },
  { x: -0.34, y: 0.28, z: -0.58 },
  { x: 0.34, y: 0.26, z: 0.58 },
  { x: -0.96, y: -0.86, z: 0.34 },
  { x: 0.96, y: -0.86, z: -0.34 },
  { x: -0.96, y: 0.86, z: -0.3 },
  { x: 0.96, y: 0.86, z: 0.3 }
];

const SKIN_TONES = {
  light: "#f4c9aa",
  medium: "#c98962",
  tan: "#a96543",
  dark: "#70432f",
  deep: "#4f2e24"
};

const HAIR_COLORS = {
  black: "#10131a",
  brown: "#3a2218",
  blonde: "#d7aa58",
  auburn: "#72351e",
  silver: "#c9d0d7"
};

const OUTFIT_COLORS = {
  cyan: "#20e7ff",
  blue: "#4d8cff",
  violet: "#8f6cff",
  green: "#27f0a0",
  magenta: "#ff4fd8",
  amber: "#ffbd4a"
};

const OUTFIT_STYLES = {
  academic: {
    primary: "#284563",
    secondary: "#f4f7f5",
    trim: "#d7a66d",
    shoes: "#f7fbff",
    accessory: "#1b2a3d"
  },
  formal: {
    primary: "#4d8cff",
    secondary: "#101722",
    trim: "#d8e8ff",
    shoes: "#f7fbff",
    accessory: "#192333"
  },
  lab: {
    primary: "#dffaff",
    secondary: "#12323a",
    trim: "#29f4d2",
    shoes: "#f7fbff",
    accessory: "#223340"
  },
  casual: {
    primary: "#27f0a0",
    secondary: "#0c2723",
    trim: "#f4feff",
    shoes: "#f7fbff",
    accessory: "#263447"
  }
};

const HEIGHT_SCALES = {
  short: 0.92,
  medium: 1,
  tall: 1.08
};

const BODY_TYPES = {
  slim: {
    bodyWidth: 0.9,
    bodyDepth: 0.88,
    limbWidth: 0.9
  },
  average: {
    bodyWidth: 1,
    bodyDepth: 1,
    limbWidth: 1
  },
  athletic: {
    bodyWidth: 1.08,
    bodyDepth: 1.04,
    limbWidth: 1.05
  },
  broad: {
    bodyWidth: 1.18,
    bodyDepth: 1.1,
    limbWidth: 1.12
  }
};

const ALLOWED_APPEARANCE = {
  gender: ["male", "female", "neutral"],
  hairStyle: ["short", "curly", "long", "bun", "buzz"],
  height: ["short", "medium", "tall"],
  bodyType: ["slim", "average", "athletic", "broad"],
  outfitStyle: Object.keys(OUTFIT_STYLES),
  outfitColor: ["auto", ...Object.keys(OUTFIT_COLORS)],
  hairColor: Object.keys(HAIR_COLORS),
  skinTone: Object.keys(SKIN_TONES)
};

const OFFICIAL_FALLBACK_MODELS = {
  male: "/digital-twin-avatar/models/male-fallback.glb",
  female: "/digital-twin-avatar/models/female-fallback.glb"
};

const instances = new WeakMap();
let modelViewerLoader = null;

class DigitalTwinAvatarInstance {
  constructor(container, studentData) {
    this.container = container;
    this.data = normalizeStudentData(studentData);
    this.root = null;
    this.renderer = null;
    this.avatarRotation = 0;
    this.handleThemeChange = () => this.syncTheme();
  }

  mount() {
    this.render();

    if (typeof window !== "undefined") {
      window.addEventListener("dt-theme-change", this.handleThemeChange);
    }

    return this;
  }

  update(nextStudentData = {}) {
    this.data = normalizeStudentData(mergeStudentData(this.data, nextStudentData));
    this.render();
    return this;
  }

  destroy() {
    if (this.renderer) {
      this.avatarRotation = this.renderer.rotation || this.avatarRotation;
      this.renderer.destroy();
      this.renderer = null;
    }

    if (this.root && this.root.parentNode) {
      this.root.parentNode.removeChild(this.root);
    }

    if (typeof window !== "undefined") {
      window.removeEventListener("dt-theme-change", this.handleThemeChange);
    }

    this.root = null;
    instances.delete(this.container);
  }

  render() {
    if (this.renderer) {
      this.avatarRotation = this.renderer.rotation || this.avatarRotation;
      this.renderer.destroy();
      this.renderer = null;
    }

    const nextRoot = createWidget(this.data);

    if (this.root && this.root.parentNode) {
      this.root.parentNode.replaceChild(nextRoot, this.root);
    } else {
      this.container.replaceChildren(nextRoot);
    }

    this.root = nextRoot;
    this.syncTheme();
    const canvas = nextRoot.querySelector(".dt-avatar-webgl-canvas");
    this.renderer = new AvatarRenderer(canvas, this.data.appearance, this.avatarRotation);

    hydrateMeshyAvatar(nextRoot, this.data);

    if (!this.renderer.isAvailable) {
      nextRoot.classList.add("dt-avatar-no-webgl");
      return;
    }

    this.renderer.start();
  }

  syncTheme() {
    if (!this.root) {
      return;
    }

    this.root.dataset.dtAvatarTheme = getDocumentTheme();
  }
}

function mount(selectorOrElement, studentData) {
  const container = resolveContainer(selectorOrElement);

  if (!container) {
    const message = `DigitalTwinAvatar.mount could not find the target container: ${String(selectorOrElement)}`;
    console.error(message);
    throw new Error(message);
  }

  const previousInstance = instances.get(container);
  if (previousInstance) {
    previousInstance.destroy();
  }

  const instance = new DigitalTwinAvatarInstance(container, studentData);
  instances.set(container, instance);
  return instance.mount();
}

function resolveContainer(selectorOrElement) {
  if (typeof selectorOrElement === "string") {
    return document.querySelector(selectorOrElement);
  }

  if (typeof Element !== "undefined" && selectorOrElement instanceof Element) {
    return selectorOrElement;
  }

  return null;
}

function getDocumentTheme() {
  if (typeof document === "undefined") {
    return "light";
  }

  return document.documentElement.getAttribute("data-theme") === "dark" ? "dark" : "light";
}

function createWidget(data) {
  const displayData = withDisplaySkills(data);
  const { profile, appearance } = displayData;
  const root = element("section", "dt-avatar-widget");
  root.setAttribute("aria-label", `${profile.name} digital twin avatar`);
  root.dataset.dtAvatarTheme = getDocumentTheme();
  root.dataset.dtAvatarSkillCount = String(displayData.skills.length);
  root.dataset.dtAvatarUsingPreviewSkills = String(!data.skills.length);
  root.dataset.dtAvatarGender = appearance.gender;
  root.dataset.dtAvatarHeight = appearance.height;
  root.dataset.dtAvatarBodyType = appearance.bodyType;
  const outfitStyle = OUTFIT_STYLES[appearance.outfitStyle] || OUTFIT_STYLES.academic;
  root.style.setProperty("--dt-avatar-skin", colorFromMap(SKIN_TONES, appearance.skinTone, "medium"));
  root.style.setProperty("--dt-avatar-hair", colorFromMap(HAIR_COLORS, appearance.hairColor, "black"));
  root.style.setProperty("--dt-avatar-outfit", getOutfitPrimaryColor(appearance));
  root.style.setProperty("--dt-avatar-shirt", outfitStyle.secondary);
  root.style.setProperty("--dt-avatar-pants", outfitStyle.trim);
  root.style.setProperty("--dt-avatar-shoes", outfitStyle.shoes);
  root.style.setProperty("--dt-avatar-network-span", `${calculateNetworkSpan(displayData.skills.length)}px`);
  root.style.setProperty("--dt-avatar-min-height", `${calculateMinHeight(displayData.skills.length)}px`);

  root.append(
    element("div", "dt-avatar-grid-layer"),
    element("div", "dt-avatar-aurora-layer"),
    createProfile(displayData),
    createSkillSummary(displayData),
    createAvatarScene(displayData),
    createOverallProgress(displayData.readiness),
    createSkillDetailPanel()
  );

  return root;
}

function withDisplaySkills(data) {
  if (Array.isArray(data.skills) && data.skills.length) {
    return data;
  }

  return {
    ...data,
    skills: PREVIEW_SKILL_NODES.map(skill => ({ ...skill, tasks: [...skill.tasks] }))
  };
}

function createProfile(data) {
  const { profile: profileData } = data;
  const profile = element("header", "dt-avatar-profile");

  const identity = element("div", "dt-avatar-identity");
  const eyebrow = element("p", "dt-avatar-eyebrow", "Digital Twin Profile");
  const name = element("h2", "dt-avatar-name", profileData.name);
  const meta = element("div", "dt-avatar-meta");
  meta.append(
    createMetaItem("Career", profileData.careerGoal),
    createMetaItem("Direction", profileData.direction),
    createMetaItem("Department", profileData.department)
  );
  identity.append(eyebrow, name, meta);

  const gpa = element("div", "dt-avatar-gpa");
  gpa.append(
    element("span", "dt-avatar-gpa-label", "GPA"),
    element("strong", "dt-avatar-gpa-value", formatGpa(profileData.gpa))
  );

  profile.append(identity, gpa);
  return profile;
}

function createMetaItem(label, value) {
  const item = element("span", "dt-avatar-meta-item");
  item.append(
    element("span", "dt-avatar-meta-label", label),
    element("strong", "dt-avatar-meta-value", value)
  );
  return item;
}

function createSkillSummary(data) {
  const summary = element("section", "dt-avatar-skill-summary");
  summary.setAttribute("aria-label", "Skill category summary");
  const counts = getSkillCategoryCounts(data.skills);

  summary.append(
    createSkillCountCard("Learned Skills", `+${counts.learned}`, "learned"),
    createSkillCountCard("Missing Skills", `-${counts.missing}`, "missing"),
    createSkillCountCard("Total Skill Nodes", String(data.skills.length), "total")
  );

  return summary;
}

function createSkillCountCard(label, value, tone) {
  const card = element("article", `dt-avatar-skill-count-card dt-avatar-skill-count-${tone}`);
  card.append(
    element("span", "dt-avatar-skill-count-label", label),
    element("strong", "dt-avatar-skill-count-value", value)
  );
  return card;
}

function createAvatarScene(data) {
  const scene = element("main", "dt-avatar-scene");
  const avatarZone = element("div", "dt-avatar-zone");
  const network = createSkillNetwork(data.skills);

  const stage = element("div", "dt-avatar-stage");
  const canvas = element("canvas", "dt-avatar-webgl-canvas");
  canvas.setAttribute("aria-hidden", "true");

  stage.append(
    element("div", "dt-avatar-avatar-glow"),
    canvas,
    createMeshyAvatarModel(data.meshyAvatar),
    createCssFallbackAvatar(data.appearance)
  );

  avatarZone.append(network, stage);
  scene.append(avatarZone);
  return scene;
}

function createMeshyAvatarModel(meshyAvatar) {
  const model = document.createElement("model-viewer");
  model.className = "dt-avatar-meshy-model";
  model.setAttribute("aria-hidden", "true");
  model.setAttribute("auto-rotate", "");
  model.setAttribute("rotation-per-second", "18deg");
  model.setAttribute("camera-orbit", "0deg 78deg 105%");
  model.setAttribute("field-of-view", "28deg");
  model.setAttribute("exposure", "0.82");
  model.setAttribute("shadow-intensity", "0.55");
  model.setAttribute("shadow-softness", "0.72");
  model.setAttribute("environment-image", "neutral");
  model.setAttribute("interaction-prompt", "none");
  model.setAttribute("loading", "eager");
  model.setAttribute("reveal", "auto");
  model.setAttribute("touch-action", "pan-y");
  model.setAttribute("disable-zoom", "");

  const initialModelUrl = confirmedAvatarModelUrl(meshyAvatar);
  if (initialModelUrl) {
    model.setAttribute("src", initialModelUrl);
    model.dataset.initialModelUrl = initialModelUrl;
  }

  if (meshyAvatar?.modelUrl) {
    model.dataset.meshyModelUrl = meshyAvatar.modelUrl;
  }
  if (meshyAvatar?.fallbackModelUrl) {
    model.dataset.fallbackModelUrl = meshyAvatar.fallbackModelUrl;
  }
  if (meshyAvatar?.fallbackThumbnailUrl) {
    model.dataset.fallbackThumbnailUrl = meshyAvatar.fallbackThumbnailUrl;
  }

  return model;
}

function hydrateMeshyAvatar(root, data) {
  const model = root.querySelector(".dt-avatar-meshy-model");
  const avatar = data.meshyAvatar;
  const targetModelUrl = confirmedAvatarModelUrl(avatar);
  const fallbackModelUrl = avatar?.fallbackModelUrl || "";
  if (!model || !targetModelUrl) {
    return;
  }

  let fallbackAttempted = false;

  const setVisibleModel = modelUrl => {
    if (!modelUrl) {
      return;
    }

    if (!sameModelUrl(model.getAttribute("src"), modelUrl)) {
      root.classList.remove("dt-avatar-using-meshy");
      model.setAttribute("src", modelUrl);
    }
  };

  const markVisible = () => {
    root.classList.add("dt-avatar-has-meshy", "dt-avatar-using-meshy");
  };

  const showFallback = () => {
    if (fallbackModelUrl && !sameModelUrl(model.getAttribute("src"), fallbackModelUrl)) {
      fallbackAttempted = true;
      setVisibleModel(fallbackModelUrl);
      return;
    }

    if (fallbackAttempted || sameModelUrl(model.getAttribute("src"), fallbackModelUrl)) {
      root.classList.remove("dt-avatar-using-meshy", "dt-avatar-has-meshy");
    }
  };

  root.classList.add("dt-avatar-has-meshy");
  model.addEventListener("load", markVisible);
  model.addEventListener("error", showFallback);

  loadModelViewerElement()
    .then(() => {
      setVisibleModel(targetModelUrl);
      if (model.loaded) {
        markVisible();
      }
    })
    .catch(() => {
      root.classList.remove("dt-avatar-has-meshy", "dt-avatar-using-meshy");
    });
}

function confirmedAvatarModelUrl(meshyAvatar) {
  if (!meshyAvatar) {
    return "";
  }

  return meshyAvatar.modelUrl || meshyAvatar.fallbackModelUrl || "";
}

function sameModelUrl(left, right) {
  if (!left || !right) {
    return false;
  }

  try {
    return new URL(left, window.location.origin).href === new URL(right, window.location.origin).href;
  } catch {
    return String(left) === String(right);
  }
}

function loadModelViewerElement() {
  if (typeof window === "undefined") {
    return Promise.reject(new Error("model-viewer requires a browser"));
  }

  if (window.customElements?.get("model-viewer")) {
    return Promise.resolve();
  }

  if (modelViewerLoader) {
    return modelViewerLoader;
  }

  modelViewerLoader = new Promise((resolve, reject) => {
    const script = document.createElement("script");
    script.type = "module";
    script.src = "/digital-twin-avatar/model-viewer.min.js";
    script.onload = () => {
      if (window.customElements?.whenDefined) {
        window.customElements.whenDefined("model-viewer").then(resolve).catch(reject);
      } else {
        resolve();
      }
    };
    script.onerror = () => reject(new Error("model-viewer failed to load"));
    document.head.append(script);
  });

  return modelViewerLoader;
}

function createSkillNetwork(skills) {
  const network = element("div", "dt-avatar-skills-network");
  network.hidden = !skills.length;
  const layout = generateSkillNodeLayout(skills.length);
  const nodes = element("div", "dt-avatar-skill-nodes");

  network.append(createSkillConnectionLines(layout));
  skills.forEach((skill, index) => {
    nodes.append(createSkillLight(skill, index, layout[index] || defaultSkillNodePoint(index)));
  });
  network.append(nodes);
  wireSkillNetworkInteractions(network, skills);
  return network;
}

function createSkillConnectionLines(layout) {
  const svg = document.createElementNS("http://www.w3.org/2000/svg", "svg");
  svg.setAttribute("class", "dt-avatar-skill-connections");
  svg.setAttribute("viewBox", "0 0 100 100");
  svg.setAttribute("preserveAspectRatio", "none");
  svg.setAttribute("aria-hidden", "true");

  generateConnectionPairs(layout).forEach(([fromIndex, toIndex]) => {
    const pathData = createConnectionPath(layout[fromIndex], layout[toIndex]);
    const path = document.createElementNS("http://www.w3.org/2000/svg", "path");
    const depth = ((layout[fromIndex]?.z || 0) + (layout[toIndex]?.z || 0)) / 2;
    path.setAttribute("d", pathData);
    path.style.setProperty("--dt-avatar-line-opacity", String(Math.max(0.12, Math.min(0.24, 0.16 + depth * 0.04))));
    svg.append(path);
  });

  return svg;
}

function createSkillLight(skill, index, point) {
  const tone = getSkillTone(skill.status, skill.progress);
  const statusClass = normalizeStatusClass(skill.status);
  const item = element("button", `dt-avatar-skill-light dt-avatar-skill-${tone.name} dt-avatar-skill-status-${statusClass}`);
  item.type = "button";
  item.dataset.skillIndex = String(index);
  item.dataset.skillKey = key(skill.name);
  item.dataset.skillStatus = skill.status || "Missing";
  item.style.setProperty("--dt-avatar-node-x", String(point.x));
  item.style.setProperty("--dt-avatar-node-y", String(point.y));
  item.style.setProperty("--dt-avatar-node-z", String(point.z));
  item.style.setProperty("--dt-avatar-node-left", `${roundNumber(point.x * 38 + point.z * 3.5)}%`);
  item.style.setProperty("--dt-avatar-node-top", `${roundNumber(point.y * 35 - point.z * 2.5)}%`);
  item.style.setProperty("--dt-avatar-node-depth", `${roundNumber(point.z * 68)}px`);
  item.style.setProperty("--dt-avatar-node-scale", String(point.scale));
  item.style.setProperty("--dt-avatar-node-active-scale", String(roundNumber(point.scale * 1.24)));
  item.style.setProperty("--dt-avatar-node-opacity", String(point.opacity));
  item.style.setProperty("--dt-avatar-progress", `${skill.progress}%`);
  item.style.setProperty("--dt-avatar-skill-color", tone.color);
  item.style.setProperty("--dt-avatar-skill-glow", tone.glow);
  item.style.setProperty("--dt-avatar-skill-delay", `${index * 90}ms`);
  item.style.zIndex = String(14 + Math.round(point.z * 6));
  item.setAttribute("aria-label", `${skill.name}: ${skill.status}, ${skill.progress}%`);
  item.title = `${skill.name} | ${skill.status} | ${skill.progress}%`;
  item.addEventListener("pointerdown", event => {
    if (event.pointerId !== undefined && item.setPointerCapture) {
      item.setPointerCapture(event.pointerId);
    }
  });
  item.addEventListener("click", event => {
    event.preventDefault();
    event.stopPropagation();
    navigateToSkillPage(skill);
  });

  const orb = element("span", "dt-avatar-skill-orb");
  const pulse = element("span", "dt-avatar-skill-pulse");
  const label = element("span", "dt-avatar-skill-content");
  label.append(
    element("span", "dt-avatar-skill-name", skill.name),
    element("span", "dt-avatar-skill-hover-progress", `${clampProgress(skill.progress)}%`)
  );
  item.append(pulse, orb, label);
  return item;
}

function wireSkillNetworkInteractions(network, skills) {
  let hoveredNode = null;

  const setHoveredNode = node => {
    if (hoveredNode === node) return;
    if (hoveredNode) {
      hoveredNode.classList.remove("is-hit-hover");
    }
    hoveredNode = node;
    if (hoveredNode) {
      hoveredNode.classList.add("is-hit-hover");
    }
  };

  network.addEventListener("pointermove", event => {
    setHoveredNode(findClosestSkillNode(event, network, true));
  });

  network.addEventListener("pointerleave", () => {
    setHoveredNode(null);
  });

  network.addEventListener("pointerdown", event => {
    const node = findClosestSkillNode(event, network, true);
    if (!node) return;
    setHoveredNode(node);
    if (event.pointerId !== undefined && network.setPointerCapture) {
      network.setPointerCapture(event.pointerId);
    }
  });

  network.addEventListener("click", event => {
    const node = findClosestSkillNode(event, network, true);
    if (!node) return;
    const skill = skills[Number(node.dataset.skillIndex)];
    if (!skill) return;
    event.preventDefault();
    event.stopPropagation();
    if (event.stopImmediatePropagation) {
      event.stopImmediatePropagation();
    }
    navigateToSkillPage(skill);
  }, true);
}

function findClosestSkillNode(event, network, useGenerousRadius = false) {
  const directNode = event.target?.closest?.(".dt-avatar-skill-light");
  if (directNode && network.contains(directNode)) {
    return directNode;
  }

  const nodes = Array.from(network.querySelectorAll(".dt-avatar-skill-light"));
  if (!nodes.length || !Number.isFinite(event.clientX) || !Number.isFinite(event.clientY)) {
    return null;
  }

  const networkRect = network.getBoundingClientRect();
  const baseRadius = useGenerousRadius
    ? Math.max(54, Math.min(86, Math.min(networkRect.width, networkRect.height) * 0.115))
    : 36;
  let closest = null;
  let closestDistance = Infinity;

  nodes.forEach(node => {
    const rect = node.getBoundingClientRect();
    if (!rect.width || !rect.height) return;
    const centerX = rect.left + rect.width / 2;
    const centerY = rect.top + rect.height / 2;
    const distance = Math.hypot(event.clientX - centerX, event.clientY - centerY);
    const nodeRadius = Math.max(baseRadius, Math.max(rect.width, rect.height) * 0.88);
    if (distance <= nodeRadius && distance < closestDistance) {
      closest = node;
      closestDistance = distance;
    }
  });

  return closest;
}

function createSkillDetailPanel() {
  const panel = element("aside", "dt-avatar-skill-detail");
  panel.setAttribute("aria-live", "polite");
  panel.hidden = true;
  return panel;
}

function showSkillDetail(source, skill) {
  const root = source.closest(".dt-avatar-widget");
  const panel = root?.querySelector(".dt-avatar-skill-detail");
  if (!root || !panel) return;

  root.querySelectorAll(".dt-avatar-skill-light.is-selected").forEach(node => {
    node.classList.remove("is-selected");
  });
  source.classList.add("is-selected");
  panel.hidden = false;
  panel.innerHTML = "";

  const tasks = Array.isArray(skill.tasks) ? skill.tasks.filter(Boolean).slice(0, 5) : [];
  const close = element("button", "dt-avatar-skill-detail-close", "Close");
  close.type = "button";
  close.addEventListener("click", () => {
    panel.hidden = true;
    source.classList.remove("is-selected");
  });

  const status = element("span", "dt-avatar-skill-detail-status", skill.status || "Missing");
  const title = element("h3", "dt-avatar-skill-detail-title", skill.name || "Skill");
  const progress = element("strong", "dt-avatar-skill-detail-progress", `${clampProgress(skill.progress)}%`);
  const progressBar = element("div", "dt-avatar-skill-detail-bar");
  progressBar.style.setProperty("--dt-avatar-detail-progress", `${clampProgress(skill.progress)}%`);
  progressBar.append(element("span", "dt-avatar-skill-detail-fill"));

  const taskTitle = element("p", "dt-avatar-skill-detail-label", "Related Roadmap Tasks");
  const taskList = element("ul", "dt-avatar-skill-detail-tasks");
  if (tasks.length) {
    tasks.forEach(task => taskList.append(element("li", "", task)));
  } else {
    taskList.append(element("li", "", "No related roadmap tasks are linked yet."));
  }

  panel.append(close, status, title, progress, progressBar, taskTitle, taskList);
}

function generateSkillNodeLayout(skillCount) {
  const count = Math.max(0, skillCount);
  const points = [];
  const minDistance = count > 22 ? 0.24 : count > 12 ? 0.32 : 0.42;

  for (let index = 0; index < count; index += 1) {
    let point = createSkillNodePoint(index, count);
    let attempts = 0;

    while (attempts < 80 && (isNodeInAvatarClearZone(point) || isNodeTooClose(point, points, minDistance))) {
      point = createSkillNodePoint(index + attempts + 1, count);
      attempts += 1;
    }

    points.push(point);
  }

  return points;
}

function createSkillNodePoint(index) {
  const slot = SKILL_NODE_SLOTS[index % SKILL_NODE_SLOTS.length];
  const cycle = Math.floor(index / SKILL_NODE_SLOTS.length);
  const drift = cycle ? ((cycle % 3) - 1) * 0.045 : 0;
  const x = clampNumber(slot.x + drift, -1.04, 1.04);
  const y = clampNumber(slot.y - drift * 0.45, -0.86, 0.86);
  const z = clampNumber(slot.z + (cycle % 2 ? -0.08 : 0.08), -0.92, 0.92);

  return {
    x: roundNumber(x),
    y: roundNumber(y),
    z: roundNumber(z),
    scale: roundNumber(0.84 + ((z + 0.95) / 1.9) * 0.12),
    opacity: roundNumber(0.78 + ((z + 0.95) / 1.9) * 0.18)
  };
}

function defaultSkillNodePoint(index) {
  return createSkillNodePoint(index);
}

function generateConnectionPairs(points) {
  const pairs = new Set();
  const groups = new Map();

  points.forEach((point, index) => {
    const region = nodeRegion(point);
    const rows = groups.get(region) || [];
    rows.push({ point, index });
    groups.set(region, rows);
  });

  groups.forEach((rows, region) => {
    rows
      .sort((a, b) => {
        if (region === "top" || region === "bottom") {
          return a.point.x - b.point.x;
        }

        return a.point.y - b.point.y;
      })
      .forEach((row, index) => {
        if (index === 0) return;
        addConnectionPair(pairs, rows[index - 1].index, row.index, points);
      });
  });

  points.forEach((point, index) => {
    const hasConnection = Array.from(pairs).some(pair => pair.startsWith(`${index}:`) || pair.endsWith(`:${index}`));
    if (hasConnection) return;
    const neighbor = nearestSafeNeighbor(points, index);
    if (neighbor !== null) {
      addConnectionPair(pairs, index, neighbor, points);
    }
  });

  return Array.from(pairs).map(pair => pair.split(":").map(Number));
}

function projectSkillNodePoint(point) {
  return {
    x: roundNumber(50 + point.x * 38 + point.z * 3.5),
    y: roundNumber(50 + point.y * 35 - point.z * 2.5)
  };
}

function isNodeInAvatarClearZone(point) {
  return Math.hypot(point.x * 1.1, point.y * 1.35) < 0.58;
}

function isNodeTooClose(point, points, minDistance) {
  return points.some(existing => Math.hypot(point.x - existing.x, point.y - existing.y, (point.z - existing.z) * 0.7) < minDistance);
}

function clampNumber(value, min, max) {
  return Math.max(min, Math.min(max, value));
}

function roundNumber(value) {
  return Math.round(value * 1000) / 1000;
}

function createConnectionPath(fromPoint, toPoint) {
  const from = projectSkillNodePoint(fromPoint);
  const to = projectSkillNodePoint(toPoint);
  if (!connectionAvoidsAvatar(fromPoint, toPoint)) {
    const route = outerConnectionRoute(fromPoint, toPoint, from, to);
    return `M ${from.x} ${from.y} C ${route.first.x} ${route.first.y} ${route.second.x} ${route.second.y} ${to.x} ${to.y}`;
  }

  const control = connectionControlPoint(fromPoint, toPoint, from, to);
  return `M ${from.x} ${from.y} Q ${control.x} ${control.y} ${to.x} ${to.y}`;
}

function outerConnectionRoute(fromPoint, toPoint, from, to) {
  const horizontalSpan = Math.abs(fromPoint.x - toPoint.x);
  const verticalSpan = Math.abs(fromPoint.y - toPoint.y);

  if (horizontalSpan >= verticalSpan) {
    const routeAbove = fromPoint.y + toPoint.y <= 0.18;
    const y = routeAbove ? 11 : 90;
    return {
      first: { x: from.x, y },
      second: { x: to.x, y }
    };
  }

  const routeLeft = fromPoint.x + toPoint.x <= 0;
  const x = routeLeft ? 9 : 91;
  return {
    first: { x, y: from.y },
    second: { x, y: to.y }
  };
}

function connectionControlPoint(fromPoint, toPoint, from, to) {
  const region = sharedConnectionRegion(fromPoint, toPoint);
  const middle = { x: (from.x + to.x) / 2, y: (from.y + to.y) / 2 };

  if (region === "left") {
    return { x: Math.min(from.x, to.x, middle.x) - 10, y: middle.y };
  }
  if (region === "right") {
    return { x: Math.max(from.x, to.x, middle.x) + 10, y: middle.y };
  }
  if (region === "top") {
    return { x: middle.x, y: Math.min(from.y, to.y, middle.y) - 9 };
  }
  if (region === "bottom") {
    return { x: middle.x, y: Math.max(from.y, to.y, middle.y) + 9 };
  }

  return { x: middle.x, y: fromPoint.y + toPoint.y < 0 ? Math.min(from.y, to.y) - 10 : Math.max(from.y, to.y) + 10 };
}

function addConnectionPair(pairs, fromIndex, toIndex, points) {
  const from = Math.min(fromIndex, toIndex);
  const to = Math.max(fromIndex, toIndex);
  if (from === to) {
    return;
  }
  pairs.add(`${from}:${to}`);
}

function nearestSafeNeighbor(points, index) {
  const point = points[index];
  const candidates = points
    .map((otherPoint, otherIndex) => ({
      otherIndex,
      distance: Math.hypot(point.x - otherPoint.x, point.y - otherPoint.y, (point.z - otherPoint.z) * 0.72)
    }))
    .filter(item => item.otherIndex !== index)
    .sort((a, b) => a.distance - b.distance);

  const match = candidates.find(item => connectionAvoidsAvatar(point, points[item.otherIndex])) || candidates[0];
  return match ? match.otherIndex : null;
}

function nodeRegion(point) {
  if (point.x <= -0.46) return "left";
  if (point.x >= 0.46) return "right";
  return point.y < 0 ? "top" : "bottom";
}

function sharedConnectionRegion(fromPoint, toPoint) {
  const fromRegion = nodeRegion(fromPoint);
  const toRegion = nodeRegion(toPoint);
  if (fromRegion === toRegion) {
    return fromRegion;
  }
  if (fromPoint.x < -0.38 && toPoint.x < -0.38) return "left";
  if (fromPoint.x > 0.38 && toPoint.x > 0.38) return "right";
  return fromPoint.y + toPoint.y < 0 ? "top" : "bottom";
}

function connectionAvoidsAvatar(fromPoint, toPoint) {
  const from = projectSkillNodePoint(fromPoint);
  const to = projectSkillNodePoint(toPoint);
  const center = { x: 50, y: 52 };
  const distance = distanceToSegment(center, from, to);
  const midpointX = (from.x + to.x) / 2;
  const midpointY = (from.y + to.y) / 2;
  const midpointDistance = Math.hypot(midpointX - center.x, (midpointY - center.y) * 1.15);
  return distance > 17 && midpointDistance > 18;
}

function distanceToSegment(point, start, end) {
  const dx = end.x - start.x;
  const dy = end.y - start.y;
  const lengthSquared = dx * dx + dy * dy || 1;
  const t = clampNumber(((point.x - start.x) * dx + (point.y - start.y) * dy) / lengthSquared, 0, 1);
  const x = start.x + t * dx;
  const y = start.y + t * dy;
  return Math.hypot(point.x - x, point.y - y);
}

function navigateToSkillPage(skill) {
  const skillKey = key(skill?.name);
  const skillSlug = skillAnchorSlug(skill?.name);
  const url = `/Student/Skills?skill=${encodeURIComponent(skillKey)}#${encodeURIComponent(`skill-${skillSlug}`)}`;
  window.location.href = url;
}

function key(value) {
  return String(value || "").trim().toLowerCase().replace(/[^a-z0-9#+]+/g, "");
}

function skillAnchorSlug(value) {
  return String(value || "")
    .trim()
    .toLowerCase()
    .replace(/#/g, " sharp ")
    .replace(/\+/g, " plus ")
    .replace(/[^a-z0-9]+/g, "-")
    .replace(/^-+|-+$/g, "") || "skill";
}

function getSkillCategoryCounts(skills) {
  return skills.reduce(
    (counts, skill) => {
      if (isLearnedSkill(skill)) {
        counts.learned += 1;
      } else {
        counts.missing += 1;
      }

      return counts;
    },
    { learned: 0, missing: 0 }
  );
}

function createOverallProgress(readiness) {
  const value = clampProgress(readiness?.overall ?? DEFAULT_STUDENT_DATA.readiness.overall);
  const section = element("section", "dt-overall-progress");
  section.setAttribute("aria-label", "Overall progress");
  section.style.setProperty("--dt-overall-progress", `${value}%`);

  const top = element("div", "dt-overall-progress-top");
  top.append(
    element("span", "dt-overall-progress-label", "Overall Progress"),
    element("strong", "dt-overall-progress-value", `${value}%`)
  );

  const bar = element("div", "dt-overall-progress-bar");
  bar.append(element("span", "dt-overall-progress-fill"));
  section.append(top, bar);

  return section;
}

function createCssFallbackAvatar(appearance) {
  const fallback = element("div", "dt-avatar-css-avatar");
  fallback.setAttribute("aria-hidden", "true");

  const avatar = element("div", "dt-avatar-css-figure");
  avatar.dataset.dtAvatarGender = appearance.gender;
  avatar.dataset.dtAvatarHairStyle = appearance.hairStyle;
  avatar.dataset.dtAvatarHeight = appearance.height;
  avatar.dataset.dtAvatarBodyType = appearance.bodyType;
  avatar.append(
    element("span", "dt-avatar-css-neck"),
    element("span", "dt-avatar-css-ear dt-avatar-css-ear-left"),
    element("span", "dt-avatar-css-ear dt-avatar-css-ear-right"),
    element("span", "dt-avatar-css-hair"),
    element("span", "dt-avatar-css-hair-swoop"),
    element("span", "dt-avatar-css-head"),
    element("span", "dt-avatar-css-eye dt-avatar-css-eye-left"),
    element("span", "dt-avatar-css-eye dt-avatar-css-eye-right"),
    element("span", "dt-avatar-css-mouth"),
    element("span", "dt-avatar-css-body"),
    element("span", "dt-avatar-css-shirt"),
    element("span", "dt-avatar-css-tie"),
    element("span", "dt-avatar-css-arm dt-avatar-css-arm-left"),
    element("span", "dt-avatar-css-arm dt-avatar-css-arm-right"),
    element("span", "dt-avatar-css-hand dt-avatar-css-hand-left"),
    element("span", "dt-avatar-css-hand dt-avatar-css-hand-right"),
    element("span", "dt-avatar-css-leg dt-avatar-css-leg-left"),
    element("span", "dt-avatar-css-leg dt-avatar-css-leg-right"),
    element("span", "dt-avatar-css-shoe dt-avatar-css-shoe-left"),
    element("span", "dt-avatar-css-shoe dt-avatar-css-shoe-right")
  );

  if (appearance.glasses) {
    avatar.append(element("span", "dt-avatar-css-glasses"));
  }

  if (appearance.beard) {
    avatar.append(element("span", "dt-avatar-css-beard"));
  }

  fallback.append(avatar);
  return fallback;
}

function element(tagName, className, text) {
  const node = document.createElement(tagName);

  if (className) {
    node.className = className;
  }

  if (text !== undefined) {
    node.textContent = text;
  }

  return node;
}

function normalizeStudentData(rawData = {}) {
  const source = isPlainObject(rawData) ? rawData : {};
  const profileSource = isPlainObject(source.profile) ? source.profile : {};
  const readinessSource = isPlainObject(source.readiness) ? source.readiness : {};
  const legacyVisualSource = isPlainObject(source.visual) ? source.visual : {};
  const appearanceSource = isPlainObject(source.appearance)
    ? source.appearance
    : legacyVisualSource;
  const meshySource = source.meshyAvatar
    ?? source.meshy_avatar
    ?? source.meshy
    ?? appearanceSource.meshyAvatar
    ?? appearanceSource.meshy_avatar
    ?? null;
  const skillSource = Array.isArray(source.skills) ? source.skills : DEFAULT_STUDENT_DATA.skills;
  const appearance = {
    gender: cleanOption(appearanceSource.gender, DEFAULT_STUDENT_DATA.appearance.gender, ALLOWED_APPEARANCE.gender),
    hairColor: cleanOption(
      appearanceSource.hairColor,
      DEFAULT_STUDENT_DATA.appearance.hairColor,
      ALLOWED_APPEARANCE.hairColor
    ),
    hairStyle: cleanOption(
      appearanceSource.hairStyle,
      DEFAULT_STUDENT_DATA.appearance.hairStyle,
      ALLOWED_APPEARANCE.hairStyle
    ),
    height: cleanOption(appearanceSource.height, DEFAULT_STUDENT_DATA.appearance.height, ALLOWED_APPEARANCE.height),
    bodyType: cleanOption(
      appearanceSource.bodyType,
      DEFAULT_STUDENT_DATA.appearance.bodyType,
      ALLOWED_APPEARANCE.bodyType
    ),
    skinTone: cleanOption(
      appearanceSource.skinTone,
      DEFAULT_STUDENT_DATA.appearance.skinTone,
      ALLOWED_APPEARANCE.skinTone
    ),
    glasses: normalizeBoolean(appearanceSource.glasses, DEFAULT_STUDENT_DATA.appearance.glasses),
    beard: normalizeBoolean(appearanceSource.beard, DEFAULT_STUDENT_DATA.appearance.beard),
    outfitStyle: cleanOption(
      appearanceSource.outfitStyle,
      DEFAULT_STUDENT_DATA.appearance.outfitStyle,
      ALLOWED_APPEARANCE.outfitStyle
    ),
    outfitColor: cleanOption(
      appearanceSource.outfitColor,
      DEFAULT_STUDENT_DATA.appearance.outfitColor,
      ALLOWED_APPEARANCE.outfitColor
    )
  };

  return {
    profile: {
      name: cleanText(profileSource.name ?? source.name, DEFAULT_STUDENT_DATA.profile.name),
      department: cleanText(
        profileSource.department ?? source.department,
        DEFAULT_STUDENT_DATA.profile.department
      ),
      careerGoal: cleanText(
        profileSource.careerGoal ?? source.careerGoal,
        DEFAULT_STUDENT_DATA.profile.careerGoal
      ),
      direction: cleanText(
        profileSource.direction ?? source.direction,
        DEFAULT_STUDENT_DATA.profile.direction
      ),
      gpa: normalizeNumber(profileSource.gpa ?? source.gpa, DEFAULT_STUDENT_DATA.profile.gpa)
    },
    readiness: {
      overall: clampProgress(readinessSource.overall ?? DEFAULT_STUDENT_DATA.readiness.overall)
    },
    appearance,
    meshyAvatar: normalizeMeshyAvatar(meshySource, appearance.gender),
    skills: skillSource.map((skill, index) => {
      const progress = clampProgress(skill?.progress ?? 0);
      const status = normalizeSkillStatus(skill?.status, progress);
      return {
        name: cleanText(skill?.name, `Skill ${index + 1}`),
        progress: status === "Learned" ? 100 : progress,
        status,
        tasks: Array.isArray(skill?.tasks) ? skill.tasks.map(item => String(item || "").trim()).filter(Boolean) : []
      };
    })
  };
}

function mergeStudentData(currentData, nextData) {
  const next = isPlainObject(nextData) ? nextData : {};
  const appearance = {
    ...currentData.appearance,
    ...(isPlainObject(next.visual) ? next.visual : {}),
    ...(isPlainObject(next.appearance) ? next.appearance : {})
  };

  return {
    ...currentData,
    ...next,
    profile: {
      ...currentData.profile,
      ...(isPlainObject(next.profile) ? next.profile : {}),
      ...(next.name !== undefined ? { name: next.name } : {}),
      ...(next.department !== undefined ? { department: next.department } : {}),
      ...(next.careerGoal !== undefined ? { careerGoal: next.careerGoal } : {}),
      ...(next.direction !== undefined ? { direction: next.direction } : {}),
      ...(next.gpa !== undefined ? { gpa: next.gpa } : {})
    },
    readiness: {
      ...currentData.readiness,
      ...(isPlainObject(next.readiness) ? next.readiness : {})
    },
    appearance,
    meshyAvatar: normalizeMeshyAvatar(next.meshyAvatar ?? next.meshy_avatar ?? currentData.meshyAvatar, appearance.gender),
    skills: Array.isArray(next.skills) ? next.skills : currentData.skills
  };
}

function normalizeMeshyAvatar(value, genderHint = "male") {
  if (!isPlainObject(value)) {
    return officialFallbackAvatarForGender(genderHint);
  }

  const modelUrls = isPlainObject(value.model_urls)
    ? value.model_urls
    : (isPlainObject(value.modelUrls) ? value.modelUrls : {});
  const rawPrimaryModelUrl = cleanText(value.modelUrl ?? value.model_url ?? modelUrls.glb ?? value.url, "");
  const taskId = cleanText(value.taskId ?? value.task_id, "");
  const primaryModelUrl = isLocalCachedAvatarOverride(taskId) ? "" : rawPrimaryModelUrl;
  const fallbackGender = cleanText(value.fallbackGender ?? value.fallback_gender ?? genderHint, "male").toLowerCase();
  const fallbackModelUrl = officialFallbackModelUrl(fallbackGender);
  const status = cleanText(value.status, "");
  const hasUsablePrimaryModel = Boolean(primaryModelUrl) && !isAvatarPendingOrFailed(status);
  const modelUrl = hasUsablePrimaryModel
    ? (primaryModelUrl || fallbackModelUrl)
    : fallbackModelUrl;
  if (!modelUrl) {
    return null;
  }

  return {
    provider: cleanText(value.provider, "meshy"),
    status,
    modelUrl,
    thumbnailUrl: cleanText(value.thumbnailUrl ?? value.thumbnail_url, ""),
    fallbackModelUrl,
    fallbackThumbnailUrl: cleanText(value.fallbackThumbnailUrl ?? value.fallback_thumbnail_url, ""),
    taskId,
    usingFallbackModel: !hasUsablePrimaryModel
  };
}

function officialFallbackAvatarForGender(gender) {
  const fallbackModelUrl = officialFallbackModelUrl(gender);
  return {
    provider: "meshy",
    status: "fallback",
    modelUrl: fallbackModelUrl,
    thumbnailUrl: "",
    fallbackModelUrl,
    fallbackThumbnailUrl: "",
    taskId: "",
    usingFallbackModel: true
  };
}

function officialFallbackModelUrl(gender) {
  return String(gender || "").trim().toLowerCase() === "female"
    ? OFFICIAL_FALLBACK_MODELS.female
    : OFFICIAL_FALLBACK_MODELS.male;
}

function isLocalCachedAvatarOverride(taskId) {
  return String(taskId || "").trim() === "local-cached-model";
}

function isAvatarPendingOrFailed(status) {
  return [
    "failed",
    "failure",
    "error",
    "cancelled",
    "canceled",
    "pending",
    "queued",
    "processing",
    "generating",
    "in_progress",
    "running"
  ].includes(String(status || "").trim().toLowerCase());
}

function cleanText(value, fallback) {
  if (value === undefined || value === null) {
    return fallback;
  }

  const text = String(value).trim();
  return text.length > 0 ? text : fallback;
}

function cleanOption(value, fallback, allowedValues) {
  const option = cleanText(value, fallback).toLowerCase();
  return allowedValues.includes(option) ? option : fallback;
}

function normalizeBoolean(value, fallback) {
  if (value === undefined || value === null) {
    return fallback;
  }

  if (typeof value === "boolean") {
    return value;
  }

  if (typeof value === "string") {
    return ["true", "yes", "1"].includes(value.trim().toLowerCase());
  }

  return Boolean(value);
}

function normalizeNumber(value, fallback) {
  const number = Number(value);
  return Number.isFinite(number) ? number : fallback;
}

function clampProgress(value) {
  const number = Number(value);
  if (!Number.isFinite(number)) {
    return 0;
  }

  return Math.max(0, Math.min(100, Math.round(number)));
}

function normalizeSkillStatus(status, progress) {
  return String(status || "").trim().toLowerCase() === "learned" || clampProgress(progress) >= 100
    ? "Learned"
    : "Missing";
}

function formatGpa(value) {
  return normalizeNumber(value, DEFAULT_STUDENT_DATA.profile.gpa).toFixed(2);
}

function isPlainObject(value) {
  return Boolean(value) && typeof value === "object" && !Array.isArray(value);
}

function colorFromMap(map, key, fallbackKey) {
  return map[key] || map[fallbackKey];
}

function getOutfitPrimaryColor(appearance) {
  const style = OUTFIT_STYLES[appearance.outfitStyle] || OUTFIT_STYLES.academic;

  if (appearance.outfitColor === "auto") {
    return style.primary;
  }

  return colorFromMap(
    OUTFIT_COLORS,
    appearance.outfitColor,
    "cyan"
  ) || style.primary;
}

function getOutfitPalette(appearance) {
  const style = OUTFIT_STYLES[appearance.outfitStyle] || OUTFIT_STYLES.academic;
  const primary = getOutfitPrimaryColor(appearance) || style.primary;

  return {
    primary: hexToRgb(primary),
    secondary: hexToRgb(style.secondary),
    trim: hexToRgb(style.trim),
    shoes: hexToRgb(style.shoes),
    accessory: hexToRgb(style.accessory)
  };
}

function getProgressTone(progress) {
  const value = clampProgress(progress);
  if (value >= 100) {
    return {
      name: "learned",
      color: "#2a6df4",
      glow: "rgba(42, 109, 244, 0.64)"
    };
  }

  if (value <= 33) {
    return {
      name: "low",
      color: "#dc2626",
      glow: "rgba(220, 38, 38, 0.58)"
    };
  }

  if (value <= 66) {
    return {
      name: "medium",
      color: "#facc15",
      glow: "rgba(250, 204, 21, 0.52)"
    };
  }

  return {
    name: "high",
    color: "#16a34a",
    glow: "rgba(22, 163, 74, 0.58)"
  };
}

function getSkillTone(status, progress) {
  if (String(status || "").trim().toLowerCase() === "learned" || clampProgress(progress) >= 100) {
    return {
      name: "learned",
      color: "#2a6df4",
      glow: "rgba(42, 109, 244, 0.64)"
    };
  }

  return getProgressTone(progress);
}

function isLearnedSkill(skill) {
  return String(skill?.status || "").trim().toLowerCase() === "learned" || clampProgress(skill?.progress) >= 100;
}

function normalizeStatusClass(value) {
  return String(value || "missing").trim().toLowerCase().replace(/[^a-z0-9]+/g, "-").replace(/^-+|-+$/g, "") || "missing";
}

function calculateNetworkSpan(skillCount) {
  return Math.min(360, Math.max(250, 250 + skillCount * 5));
}

function calculateMinHeight(skillCount) {
  return Math.min(780, Math.max(590, 590 + Math.max(0, skillCount - 6) * 24));
}

class AvatarRenderer {
  constructor(canvas, appearance, initialRotation = 0) {
    this.canvas = canvas;
    this.appearance = appearance;
    this.gl = canvas?.getContext("webgl", { alpha: true, antialias: true });
    this.isAvailable = Boolean(this.gl);
    this.program = null;
    this.locations = null;
    this.meshes = {};
    this.parts = [];
    this.animationFrame = null;
    this.resizeObserver = null;
    this.rotation = Number.isFinite(initialRotation) ? initialRotation : 0;
    this.lastTime = 0;

    if (!this.isAvailable) {
      return;
    }

    this.setup();
  }

  setup() {
    const gl = this.gl;
    this.program = createProgram(gl, VERTEX_SHADER, FRAGMENT_SHADER);
    this.locations = {
      position: gl.getAttribLocation(this.program, "aPosition"),
      normal: gl.getAttribLocation(this.program, "aNormal"),
      model: gl.getUniformLocation(this.program, "uModel"),
      normalMatrix: gl.getUniformLocation(this.program, "uNormalMatrix"),
      viewProjection: gl.getUniformLocation(this.program, "uViewProjection"),
      color: gl.getUniformLocation(this.program, "uColor")
    };

    gl.enable(gl.DEPTH_TEST);
    gl.depthFunc(gl.LEQUAL);
    gl.clearColor(0, 0, 0, 0);

    this.meshes = {
      sphere: createMesh(gl, createSphereGeometry(32, 44)),
      cylinder: createMesh(gl, createCylinderGeometry(1, 1, 1, 42)),
      torso: createMesh(gl, createCylinderGeometry(0.48, 0.72, 1, 52)),
      box: createMesh(gl, createBoxGeometry(1, 1, 1)),
      torus: createMesh(gl, createTorusGeometry(1, 0.12, 40, 12))
    };

    this.parts = createAvatarParts(this.meshes, this.appearance);
    this.resizeObserver = new ResizeObserver(() => this.resize());
    this.resizeObserver.observe(this.canvas);
    this.resize();
  }

  start() {
    this.lastTime = performance.now();
    const tick = (time) => {
      const delta = Math.min(32, time - this.lastTime);
      this.lastTime = time;
      this.rotation += delta * 0.00072;
      this.draw();
      this.animationFrame = requestAnimationFrame(tick);
    };

    this.animationFrame = requestAnimationFrame(tick);
  }

  resize() {
    const gl = this.gl;
    const rect = this.canvas.getBoundingClientRect();
    const ratio = Math.min(window.devicePixelRatio || 1, 2);
    const width = Math.max(1, Math.round(rect.width * ratio));
    const height = Math.max(1, Math.round(rect.height * ratio));

    if (this.canvas.width !== width || this.canvas.height !== height) {
      this.canvas.width = width;
      this.canvas.height = height;
    }

    gl.viewport(0, 0, width, height);
  }

  draw() {
    const gl = this.gl;
    const aspect = this.canvas.width / Math.max(1, this.canvas.height);
    const projection = mat4Perspective((36 * Math.PI) / 180, aspect, 0.1, 100);
    const view = mat4LookAt([0, 0.34, 7.15], [0, 0.22, 0], [0, 1, 0]);
    const viewProjection = mat4Multiply(projection, view);
    const group = mat4Scale(mat4RotateY(mat4RotateX(mat4Identity(), -0.05), this.rotation), [1.03, 1.03, 1.03]);

    gl.clear(gl.COLOR_BUFFER_BIT | gl.DEPTH_BUFFER_BIT);
    gl.useProgram(this.program);
    gl.uniformMatrix4fv(this.locations.viewProjection, false, viewProjection);

    this.parts.forEach((part) => {
      const model = mat4Multiply(group, part.model);
      const normalMatrix = mat3NormalFromMat4(model);
      gl.uniformMatrix4fv(this.locations.model, false, model);
      gl.uniformMatrix3fv(this.locations.normalMatrix, false, normalMatrix);
      gl.uniform3fv(this.locations.color, part.color);
      drawMesh(gl, part.mesh, this.locations);
    });
  }

  destroy() {
    if (this.animationFrame) {
      cancelAnimationFrame(this.animationFrame);
      this.animationFrame = null;
    }

    if (this.resizeObserver) {
      this.resizeObserver.disconnect();
      this.resizeObserver = null;
    }
  }
}

function createAvatarParts(meshes, appearance) {
  const design = getAvatarDesign(appearance);
  const parts = [];

  appendStudentBody(parts, meshes, design);
  appendStudentHead(parts, meshes, design);

  return parts;
}

function getAvatarDesign(appearance) {
  const skin = hexToRgb(colorFromMap(SKIN_TONES, appearance.skinTone, "medium"));
  const rawHair = hexToRgb(colorFromMap(HAIR_COLORS, appearance.hairColor, "black"));
  const palette = getOutfitPalette(appearance);
  const shape = getAvatarShape(appearance);
  const hairMix = appearance.hairColor === "black" ? 0.12 : 0.05;
  const blazer = palette.primary;
  const pants = palette.trim;
  const shirt = palette.secondary;

  return {
    appearance,
    shape,
    y: (value) => value * shape.heightScale,
    skin: mixColor(skin, [1, 0.94, 0.88], 0.08),
    skinShade: scaleColor(skin, 0.8),
    skinHighlight: mixColor(skin, [1, 0.96, 0.9], 0.22),
    cheek: mixColor(skin, hexToRgb("#ff6f8a"), 0.3),
    hair: mixColor(rawHair, [1, 1, 1], hairMix),
    hairDark: scaleColor(rawHair, 0.66),
    hairLight: mixColor(rawHair, [1, 1, 1], appearance.hairColor === "black" ? 0.24 : 0.16),
    eyeWhite: hexToRgb("#fff7eb"),
    iris: appearance.hairColor === "blonde" ? hexToRgb("#6d8f74") : hexToRgb("#3a281f"),
    pupil: hexToRgb("#11151b"),
    mouth: hexToRgb("#9f3e52"),
    lip: hexToRgb("#f06f86"),
    outfit: {
      blazer,
      blazerDark: scaleColor(blazer, 0.58),
      blazerLight: mixColor(blazer, [1, 1, 1], 0.13),
      shirt,
      shirtShadow: scaleColor(shirt, 0.78),
      pants: mixColor(pants, [1, 1, 1], 0.04),
      pantsDark: scaleColor(pants, 0.76),
      shoes: palette.shoes,
      sole: hexToRgb("#d9e4ec"),
      tie: palette.accessory
    }
  };
}

function getAvatarShape(appearance) {
  const body = BODY_TYPES[appearance.bodyType] || BODY_TYPES.average;
  const heightScale = HEIGHT_SCALES[appearance.height] || HEIGHT_SCALES.medium;
  const feminine = appearance.gender === "female";
  const neutral = appearance.gender === "neutral";
  const bodyWidth = body.bodyWidth * (feminine ? 0.92 : neutral ? 0.96 : 1);

  return {
    heightScale,
    bodyWidth,
    bodyDepth: body.bodyDepth,
    limbWidth: body.limbWidth * (feminine ? 0.92 : 1),
    headWidth: feminine ? 0.54 : 0.56,
    headHeight: feminine ? 0.6 : 0.59,
    headDepth: feminine ? 0.5 : 0.52,
    shoulderWidth: bodyWidth * (feminine ? 0.62 : 0.68),
    handSize: feminine ? 0.93 : 1
  };
}

function appendStudentBody(parts, meshes, design) {
  const { shape, y, skin, skinShade, skinHighlight, outfit } = design;
  const bw = shape.bodyWidth;
  const bd = shape.bodyDepth;
  const lw = shape.limbWidth;

  addPart(parts, meshes.sphere, outfit.pantsDark, [0, y(-0.34), -0.02], [0, 0, 0], [0.5 * bw, 0.18, 0.34 * bd]);
  addCapsuleBetween(parts, meshes, outfit.pants, [-0.2 * bw, y(-0.43), 0.02], [-0.28 * bw, y(-1.22), 0.04], 0.15 * lw);
  addCapsuleBetween(parts, meshes, outfit.pants, [0.2 * bw, y(-0.43), 0.02], [0.28 * bw, y(-1.22), 0.04], 0.15 * lw);
  addPart(parts, meshes.sphere, outfit.pantsDark, [-0.25 * bw, y(-0.82), 0.08], [0, 0, 0], [0.17 * lw, 0.09, 0.16]);
  addPart(parts, meshes.sphere, outfit.pantsDark, [0.25 * bw, y(-0.82), 0.08], [0, 0, 0], [0.17 * lw, 0.09, 0.16]);

  addPart(parts, meshes.sphere, outfit.shoes, [-0.3 * bw, y(-1.47), 0.18], [0, 0, 0], [0.29, 0.11, 0.42]);
  addPart(parts, meshes.sphere, outfit.shoes, [0.3 * bw, y(-1.47), 0.18], [0, 0, 0], [0.29, 0.11, 0.42]);
  addPart(parts, meshes.sphere, outfit.sole, [-0.3 * bw, y(-1.54), 0.2], [0, 0, 0], [0.31, 0.035, 0.43]);
  addPart(parts, meshes.sphere, outfit.sole, [0.3 * bw, y(-1.54), 0.2], [0, 0, 0], [0.31, 0.035, 0.43]);
  addPart(parts, meshes.sphere, mixColor(outfit.shoes, [1, 1, 1], 0.16), [-0.3 * bw, y(-1.43), 0.44], [0, 0, 0], [0.18, 0.045, 0.06]);
  addPart(parts, meshes.sphere, mixColor(outfit.shoes, [1, 1, 1], 0.16), [0.3 * bw, y(-1.43), 0.44], [0, 0, 0], [0.18, 0.045, 0.06]);

  addPart(parts, meshes.torso, outfit.blazer, [0, y(0.12), 0], [0, 0, 0], [0.82 * bw, 0.94 * shape.heightScale, 0.46 * bd]);
  addPart(parts, meshes.sphere, outfit.blazerLight, [0, y(0.58), 0.02], [0, 0, 0], [0.62 * bw, 0.15, 0.34 * bd]);
  addPart(parts, meshes.sphere, outfit.shirt, [0, y(0.16), 0.44], [0, 0, 0], [0.31 * bw, 0.58 * shape.heightScale, 0.05]);
  addPart(parts, meshes.sphere, outfit.blazerDark, [-0.24 * bw, y(0.11), 0.45], [0, 0, -0.08], [0.22 * bw, 0.58 * shape.heightScale, 0.052]);
  addPart(parts, meshes.sphere, outfit.blazerDark, [0.24 * bw, y(0.11), 0.45], [0, 0, 0.08], [0.22 * bw, 0.58 * shape.heightScale, 0.052]);
  addPart(parts, meshes.sphere, outfit.shirt, [-0.15 * bw, y(0.62), 0.49], [0, 0, -0.28], [0.18, 0.06, 0.03]);
  addPart(parts, meshes.sphere, outfit.shirt, [0.15 * bw, y(0.62), 0.49], [0, 0, 0.28], [0.18, 0.06, 0.03]);
  addPart(parts, meshes.sphere, outfit.tie, [0, y(0.48), 0.52], [0, 0, 0], [0.07, 0.07, 0.026]);
  addPart(parts, meshes.box, outfit.tie, [0, y(0.24), 0.52], [0, 0, 0], [0.075, 0.36 * shape.heightScale, 0.03]);
  addPart(parts, meshes.cylinder, outfit.blazerLight, [0, y(0.61), 0.02], [0, 0, Math.PI / 2], [0.12, 1.18 * bw, 0.12]);

  addCapsuleBetween(parts, meshes, outfit.blazer, [-0.58 * bw, y(0.52), 0.02], [-0.74 * bw, y(-0.22), 0.1], 0.125 * lw);
  addCapsuleBetween(parts, meshes, outfit.blazer, [0.58 * bw, y(0.52), 0.02], [0.74 * bw, y(-0.22), 0.1], 0.125 * lw);
  addPart(parts, meshes.sphere, outfit.shirtShadow, [-0.74 * bw, y(-0.27), 0.12], [0, 0, 0], [0.13 * lw, 0.055, 0.11]);
  addPart(parts, meshes.sphere, outfit.shirtShadow, [0.74 * bw, y(-0.27), 0.12], [0, 0, 0], [0.13 * lw, 0.055, 0.11]);
  addCapsuleBetween(parts, meshes, skin, [-0.74 * bw, y(-0.32), 0.13], [-0.72 * bw, y(-0.52), 0.15], 0.09 * lw);
  addCapsuleBetween(parts, meshes, skin, [0.74 * bw, y(-0.32), 0.13], [0.72 * bw, y(-0.52), 0.15], 0.09 * lw);
  addPart(parts, meshes.sphere, skinHighlight, [-0.72 * bw, y(-0.62), 0.17], [0, 0, 0], [0.13 * shape.handSize, 0.16, 0.105]);
  addPart(parts, meshes.sphere, skinHighlight, [0.72 * bw, y(-0.62), 0.17], [0, 0, 0], [0.13 * shape.handSize, 0.16, 0.105]);
  addPart(parts, meshes.sphere, skinShade, [-0.62 * bw, y(-0.58), 0.2], [0, 0, 0], [0.045, 0.08, 0.045]);
  addPart(parts, meshes.sphere, skinShade, [0.62 * bw, y(-0.58), 0.2], [0, 0, 0], [0.045, 0.08, 0.045]);
}

function appendStudentHead(parts, meshes, design) {
  const { shape, y, skin, skinShade, skinHighlight } = design;

  addPart(parts, meshes.cylinder, skin, [0, y(0.78), 0], [0, 0, 0], [0.145, 0.28 * shape.heightScale, 0.145]);
  addPart(parts, meshes.sphere, skinHighlight, [0, y(1.43), 0.02], [0, 0, 0], [shape.headWidth, shape.headHeight, shape.headDepth]);
  addPart(parts, meshes.sphere, skin, [0, y(1.18), 0.12], [0, 0, 0], [shape.headWidth * 0.84, 0.22, shape.headDepth * 0.76]);
  addPart(parts, meshes.sphere, skin, [-0.49, y(1.43), 0.03], [0, 0, 0], [0.085, 0.12, 0.055]);
  addPart(parts, meshes.sphere, skin, [0.49, y(1.43), 0.03], [0, 0, 0], [0.085, 0.12, 0.055]);
  addPart(parts, meshes.sphere, skinShade, [-0.505, y(1.42), 0.055], [0, 0, 0], [0.038, 0.07, 0.022]);
  addPart(parts, meshes.sphere, skinShade, [0.505, y(1.42), 0.055], [0, 0, 0], [0.038, 0.07, 0.022]);

  appendStudentHair(parts, meshes, design);
  appendStudentFace(parts, meshes, design);
}

function appendStudentHair(parts, meshes, design) {
  const { appearance, shape, y, hair, hairDark, hairLight } = design;
  const sy = shape.heightScale;

  addPart(parts, meshes.sphere, hairDark, [0, y(1.72), -0.08], [0, 0, 0], [shape.headWidth * 1.03, 0.23 * sy, shape.headDepth * 0.94]);
  addPart(parts, meshes.sphere, hairDark, [-0.42, y(1.49), -0.02], [0, 0, 0], [0.11, 0.25 * sy, 0.09]);
  addPart(parts, meshes.sphere, hairDark, [0.42, y(1.49), -0.02], [0, 0, 0], [0.11, 0.25 * sy, 0.09]);

  if (appearance.hairStyle === "buzz") {
    addPart(parts, meshes.sphere, hair, [0, y(1.72), 0.04], [0, 0, 0], [shape.headWidth * 0.96, 0.08 * sy, shape.headDepth * 0.92]);
    addPart(parts, meshes.sphere, hairDark, [0, y(1.6), 0.43], [0, 0, 0], [0.36, 0.045 * sy, 0.04]);
    return;
  }

  if (appearance.hairStyle === "curly") {
    [
      [-0.35, 1.63, 0.32, 0.16, hairDark],
      [-0.2, 1.78, 0.43, 0.18, hair],
      [0, 1.85, 0.45, 0.19, hairLight],
      [0.22, 1.78, 0.4, 0.17, hair],
      [0.38, 1.62, 0.28, 0.15, hairDark],
      [-0.07, 1.66, 0.5, 0.15, hair],
      [0.15, 1.64, 0.49, 0.13, hairDark]
    ].forEach(([x, yy, z, size, color]) => {
      addPart(parts, meshes.sphere, color, [x, y(yy), z], [0, 0, 0], [size, size * 0.88 * sy, size * 0.86]);
    });
    return;
  }

  if (appearance.hairStyle === "long") {
    addPart(parts, meshes.sphere, hairDark, [-0.43, y(1.25), -0.06], [0, 0, 0], [0.15, 0.48 * sy, 0.12]);
    addPart(parts, meshes.sphere, hairDark, [0.43, y(1.25), -0.06], [0, 0, 0], [0.15, 0.48 * sy, 0.12]);
    addPart(parts, meshes.sphere, hairDark, [0, y(1.28), -0.39], [0, 0, 0], [0.38, 0.48 * sy, 0.12]);
  }

  if (appearance.hairStyle === "bun") {
    addPart(parts, meshes.sphere, hairDark, [0, y(1.74), -0.5], [0, 0, 0], [0.2, 0.2 * sy, 0.2]);
    addPart(parts, meshes.sphere, hair, [0, y(1.73), -0.34], [0, 0, 0], [0.16, 0.1 * sy, 0.08]);
  }

  [
    [-0.34, 1.62, 0.29, 0.18, 0.14, hairDark],
    [-0.17, 1.73, 0.43, 0.24, 0.13, hair],
    [0.06, 1.82, 0.43, 0.27, 0.14, hairLight],
    [0.28, 1.73, 0.32, 0.21, 0.13, hair],
    [0.4, 1.58, 0.14, 0.14, 0.16, hairDark],
    [-0.08, 1.62, 0.52, 0.17, 0.07, hair],
    [0.17, 1.61, 0.49, 0.16, 0.065, hairDark]
  ].forEach(([x, yy, z, sx, syScale, color]) => {
    addPart(parts, meshes.sphere, color, [x, y(yy), z], [0, 0, 0], [sx, syScale * sy, sx * 0.78]);
  });
}

function appendStudentFace(parts, meshes, design) {
  const { appearance, y, skinShade, cheek, hairDark, eyeWhite, iris, pupil, mouth, lip } = design;
  const eyeY = y(1.49);
  const eyeZ = 0.505;
  const eyeOffset = appearance.gender === "female" ? 0.165 : 0.175;

  addPart(parts, meshes.sphere, eyeWhite, [-eyeOffset, eyeY, eyeZ], [0, 0, 0], [0.128, 0.092, 0.032]);
  addPart(parts, meshes.sphere, eyeWhite, [eyeOffset, eyeY, eyeZ], [0, 0, 0], [0.128, 0.092, 0.032]);
  addPart(parts, meshes.sphere, iris, [-eyeOffset, eyeY - 0.006, eyeZ + 0.026], [0, 0, 0], [0.058, 0.06, 0.016]);
  addPart(parts, meshes.sphere, iris, [eyeOffset, eyeY - 0.006, eyeZ + 0.026], [0, 0, 0], [0.058, 0.06, 0.016]);
  addPart(parts, meshes.sphere, pupil, [-eyeOffset, eyeY - 0.008, eyeZ + 0.043], [0, 0, 0], [0.028, 0.033, 0.009]);
  addPart(parts, meshes.sphere, pupil, [eyeOffset, eyeY - 0.008, eyeZ + 0.043], [0, 0, 0], [0.028, 0.033, 0.009]);
  addPart(parts, meshes.sphere, eyeWhite, [-eyeOffset + 0.024, eyeY + 0.03, eyeZ + 0.055], [0, 0, 0], [0.017, 0.017, 0.005]);
  addPart(parts, meshes.sphere, eyeWhite, [eyeOffset + 0.024, eyeY + 0.03, eyeZ + 0.055], [0, 0, 0], [0.017, 0.017, 0.005]);

  addPart(parts, meshes.cylinder, hairDark, [-eyeOffset, y(1.62), 0.515], [0, 0, Math.PI / 2 + 0.12], [0.011, 0.17, 0.011]);
  addPart(parts, meshes.cylinder, hairDark, [eyeOffset, y(1.62), 0.515], [0, 0, Math.PI / 2 - 0.12], [0.011, 0.17, 0.011]);

  if (appearance.gender === "female") {
    addPart(parts, meshes.cylinder, hairDark, [-0.29, y(1.51), 0.535], [0, 0, -0.42], [0.007, 0.07, 0.007]);
    addPart(parts, meshes.cylinder, hairDark, [0.29, y(1.51), 0.535], [0, 0, 0.42], [0.007, 0.07, 0.007]);
  }

  addPart(parts, meshes.sphere, skinShade, [0, y(1.39), 0.535], [0, 0, 0], [0.04, 0.07, 0.024]);
  addPart(parts, meshes.sphere, cheek, [-0.29, y(1.31), 0.505], [0, 0, 0], [0.08, 0.037, 0.015]);
  addPart(parts, meshes.sphere, cheek, [0.29, y(1.31), 0.505], [0, 0, 0], [0.08, 0.037, 0.015]);
  addPart(parts, meshes.sphere, mouth, [0, y(1.22), 0.535], [0, 0, 0], [0.155, 0.057, 0.018]);
  addPart(parts, meshes.sphere, eyeWhite, [0, y(1.246), 0.552], [0, 0, 0], [0.112, 0.022, 0.008]);
  addPart(parts, meshes.sphere, lip, [0, y(1.191), 0.548], [0, 0, 0], [0.095, 0.018, 0.009]);

  if (appearance.beard) {
    appendTrimmedBeard(parts, meshes, design);
  }

  if (appearance.glasses) {
    appendGlasses(parts, meshes, design);
  }
}

function appendTrimmedBeard(parts, meshes, design) {
  const { y, hairDark } = design;
  const beard = mixColor(hairDark, [1, 1, 1], 0.08);

  addPart(parts, meshes.sphere, beard, [0, y(1.16), 0.495], [0, 0, 0], [0.24, 0.08, 0.028]);
  addPart(parts, meshes.sphere, beard, [-0.16, y(1.28), 0.512], [0, 0, 0], [0.09, 0.036, 0.016]);
  addPart(parts, meshes.sphere, beard, [0.16, y(1.28), 0.512], [0, 0, 0], [0.09, 0.036, 0.016]);
}

function appendGlasses(parts, meshes, design) {
  const { y, pupil } = design;
  const frame = mixColor(pupil, [1, 1, 1], 0.1);
  const glassY = y(1.49);

  addPart(parts, meshes.torus, frame, [-0.175, glassY, 0.562], [0, 0, 0], [0.122, 0.09, 0.025]);
  addPart(parts, meshes.torus, frame, [0.175, glassY, 0.562], [0, 0, 0], [0.122, 0.09, 0.025]);
  addPart(parts, meshes.cylinder, frame, [0, glassY, 0.564], [0, 0, Math.PI / 2], [0.006, 0.105, 0.006]);
  addPart(parts, meshes.cylinder, frame, [-0.31, y(1.5), 0.505], [0, 0.38, 0.18], [0.005, 0.13, 0.005]);
  addPart(parts, meshes.cylinder, frame, [0.31, y(1.5), 0.505], [0, -0.38, -0.18], [0.005, 0.13, 0.005]);
}

function addCapsuleBetween(parts, meshes, color, start, end, radius) {
  const center = [
    (start[0] + end[0]) / 2,
    (start[1] + end[1]) / 2,
    (start[2] + end[2]) / 2
  ];
  const length = Math.hypot(end[0] - start[0], end[1] - start[1]);
  const rotationZ = Math.atan2(-(start[0] - center[0]), start[1] - center[1]);

  addCapsule(parts, meshes, color, center, rotationZ, radius, length);
}

function addCapsule(parts, meshes, color, center, rotationZ, radius, length) {
  addPart(parts, meshes.cylinder, color, center, [0, 0, rotationZ], [radius, length, radius]);
  const dx = -Math.sin(rotationZ) * length * 0.5;
  const dy = Math.cos(rotationZ) * length * 0.5;
  addPart(parts, meshes.sphere, color, [center[0] + dx, center[1] + dy, center[2]], [0, 0, 0], [radius, radius, radius]);
  addPart(parts, meshes.sphere, color, [center[0] - dx, center[1] - dy, center[2]], [0, 0, 0], [radius, radius, radius]);
}

function addPart(parts, mesh, color, translation, rotation, scale) {
  parts.push(part(mesh, color, transform(translation, rotation, scale)));
}

function part(mesh, color, model) {
  return { mesh, color, model };
}

function transform(translation, rotation, scale) {
  let matrix = mat4Identity();
  matrix = mat4Translate(matrix, translation);
  matrix = mat4RotateX(matrix, rotation[0]);
  matrix = mat4RotateY(matrix, rotation[1]);
  matrix = mat4RotateZ(matrix, rotation[2]);
  matrix = mat4Scale(matrix, scale);
  return matrix;
}

const VERTEX_SHADER = `
  attribute vec3 aPosition;
  attribute vec3 aNormal;

  uniform mat4 uModel;
  uniform mat4 uViewProjection;
  uniform mat3 uNormalMatrix;

  varying vec3 vNormal;

  void main() {
    vNormal = normalize(uNormalMatrix * aNormal);
    gl_Position = uViewProjection * uModel * vec4(aPosition, 1.0);
  }
`;

const FRAGMENT_SHADER = `
  precision mediump float;

  uniform vec3 uColor;
  varying vec3 vNormal;

  void main() {
    vec3 normal = normalize(vNormal);
    vec3 lightA = normalize(vec3(-0.25, 0.86, 0.52));
    vec3 lightB = normalize(vec3(0.72, 0.22, 0.44));
    vec3 viewDir = normalize(vec3(0.0, 0.12, 1.0));
    vec3 halfDir = normalize(lightA + viewDir);
    float diffuse = max(dot(normal, lightA), 0.0);
    float fill = max(dot(normal, lightB), 0.0) * 0.2;
    float specular = pow(max(dot(normal, halfDir), 0.0), 32.0) * 0.12;
    float rim = pow(1.0 - max(normal.z, 0.0), 2.0) * 0.08;
    vec3 color = uColor * (0.5 + diffuse * 0.54 + fill) + vec3(1.0, 0.94, 0.84) * specular + vec3(0.76, 0.88, 1.0) * rim;
    gl_FragColor = vec4(color, 1.0);
  }
`;

function createProgram(gl, vertexSource, fragmentSource) {
  const vertexShader = compileShader(gl, gl.VERTEX_SHADER, vertexSource);
  const fragmentShader = compileShader(gl, gl.FRAGMENT_SHADER, fragmentSource);
  const program = gl.createProgram();

  gl.attachShader(program, vertexShader);
  gl.attachShader(program, fragmentShader);
  gl.linkProgram(program);

  if (!gl.getProgramParameter(program, gl.LINK_STATUS)) {
    throw new Error(`DigitalTwinAvatar WebGL program failed: ${gl.getProgramInfoLog(program)}`);
  }

  return program;
}

function compileShader(gl, type, source) {
  const shader = gl.createShader(type);
  gl.shaderSource(shader, source);
  gl.compileShader(shader);

  if (!gl.getShaderParameter(shader, gl.COMPILE_STATUS)) {
    throw new Error(`DigitalTwinAvatar WebGL shader failed: ${gl.getShaderInfoLog(shader)}`);
  }

  return shader;
}

function createMesh(gl, geometry) {
  const positionBuffer = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, positionBuffer);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(geometry.positions), gl.STATIC_DRAW);

  const normalBuffer = gl.createBuffer();
  gl.bindBuffer(gl.ARRAY_BUFFER, normalBuffer);
  gl.bufferData(gl.ARRAY_BUFFER, new Float32Array(geometry.normals), gl.STATIC_DRAW);

  const indexBuffer = gl.createBuffer();
  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, indexBuffer);
  gl.bufferData(gl.ELEMENT_ARRAY_BUFFER, new Uint16Array(geometry.indices), gl.STATIC_DRAW);

  return {
    positionBuffer,
    normalBuffer,
    indexBuffer,
    indexCount: geometry.indices.length
  };
}

function drawMesh(gl, mesh, locations) {
  gl.bindBuffer(gl.ARRAY_BUFFER, mesh.positionBuffer);
  gl.enableVertexAttribArray(locations.position);
  gl.vertexAttribPointer(locations.position, 3, gl.FLOAT, false, 0, 0);

  gl.bindBuffer(gl.ARRAY_BUFFER, mesh.normalBuffer);
  gl.enableVertexAttribArray(locations.normal);
  gl.vertexAttribPointer(locations.normal, 3, gl.FLOAT, false, 0, 0);

  gl.bindBuffer(gl.ELEMENT_ARRAY_BUFFER, mesh.indexBuffer);
  gl.drawElements(gl.TRIANGLES, mesh.indexCount, gl.UNSIGNED_SHORT, 0);
}

function createSphereGeometry(latBands, lonBands) {
  const positions = [];
  const normals = [];
  const indices = [];

  for (let lat = 0; lat <= latBands; lat += 1) {
    const phi = (lat * Math.PI) / latBands;
    const sinPhi = Math.sin(phi);
    const cosPhi = Math.cos(phi);

    for (let lon = 0; lon <= lonBands; lon += 1) {
      const theta = (lon * Math.PI * 2) / lonBands;
      const x = sinPhi * Math.cos(theta);
      const y = cosPhi;
      const z = sinPhi * Math.sin(theta);
      positions.push(x, y, z);
      normals.push(x, y, z);
    }
  }

  for (let lat = 0; lat < latBands; lat += 1) {
    for (let lon = 0; lon < lonBands; lon += 1) {
      const first = lat * (lonBands + 1) + lon;
      const second = first + lonBands + 1;
      indices.push(first, second, first + 1, second, second + 1, first + 1);
    }
  }

  return { positions, normals, indices };
}

function createCylinderGeometry(radiusBottom, radiusTop, height, segments) {
  const positions = [];
  const normals = [];
  const indices = [];
  const half = height / 2;
  const slope = radiusBottom - radiusTop;

  for (let i = 0; i <= segments; i += 1) {
    const angle = (i / segments) * Math.PI * 2;
    const cos = Math.cos(angle);
    const sin = Math.sin(angle);
    const normal = normalizeVector([cos, slope, sin]);

    positions.push(radiusBottom * cos, -half, radiusBottom * sin);
    positions.push(radiusTop * cos, half, radiusTop * sin);
    normals.push(...normal, ...normal);
  }

  for (let i = 0; i < segments; i += 1) {
    const bottomA = i * 2;
    const topA = bottomA + 1;
    const bottomB = bottomA + 2;
    const topB = bottomA + 3;
    indices.push(bottomA, bottomB, topA, topA, bottomB, topB);
  }

  const bottomCenter = positions.length / 3;
  positions.push(0, -half, 0);
  normals.push(0, -1, 0);

  for (let i = 0; i <= segments; i += 1) {
    const angle = (i / segments) * Math.PI * 2;
    positions.push(radiusBottom * Math.cos(angle), -half, radiusBottom * Math.sin(angle));
    normals.push(0, -1, 0);
  }

  for (let i = 0; i < segments; i += 1) {
    indices.push(bottomCenter, bottomCenter + i + 1, bottomCenter + i + 2);
  }

  const topCenter = positions.length / 3;
  positions.push(0, half, 0);
  normals.push(0, 1, 0);

  for (let i = 0; i <= segments; i += 1) {
    const angle = (i / segments) * Math.PI * 2;
    positions.push(radiusTop * Math.cos(angle), half, radiusTop * Math.sin(angle));
    normals.push(0, 1, 0);
  }

  for (let i = 0; i < segments; i += 1) {
    indices.push(topCenter, topCenter + i + 2, topCenter + i + 1);
  }

  return { positions, normals, indices };
}

function createBoxGeometry(width, height, depth) {
  const x = width / 2;
  const y = height / 2;
  const z = depth / 2;
  const faces = [
    [[-x, -y, z], [x, -y, z], [x, y, z], [-x, y, z], [0, 0, 1]],
    [[x, -y, -z], [-x, -y, -z], [-x, y, -z], [x, y, -z], [0, 0, -1]],
    [[-x, y, z], [x, y, z], [x, y, -z], [-x, y, -z], [0, 1, 0]],
    [[-x, -y, -z], [x, -y, -z], [x, -y, z], [-x, -y, z], [0, -1, 0]],
    [[x, -y, z], [x, -y, -z], [x, y, -z], [x, y, z], [1, 0, 0]],
    [[-x, -y, -z], [-x, -y, z], [-x, y, z], [-x, y, -z], [-1, 0, 0]]
  ];

  const positions = [];
  const normals = [];
  const indices = [];

  faces.forEach((face) => {
    const start = positions.length / 3;
    const normal = face[4];
    face.slice(0, 4).forEach((point) => {
      positions.push(...point);
      normals.push(...normal);
    });
    indices.push(start, start + 1, start + 2, start, start + 2, start + 3);
  });

  return { positions, normals, indices };
}

function createTorusGeometry(majorRadius, minorRadius, majorSegments, minorSegments) {
  const positions = [];
  const normals = [];
  const indices = [];

  for (let i = 0; i <= majorSegments; i += 1) {
    const u = (i / majorSegments) * Math.PI * 2;
    const cosU = Math.cos(u);
    const sinU = Math.sin(u);

    for (let j = 0; j <= minorSegments; j += 1) {
      const v = (j / minorSegments) * Math.PI * 2;
      const cosV = Math.cos(v);
      const sinV = Math.sin(v);
      const x = (majorRadius + minorRadius * cosV) * cosU;
      const y = (majorRadius + minorRadius * cosV) * sinU;
      const z = minorRadius * sinV;
      const nx = cosV * cosU;
      const ny = cosV * sinU;
      const nz = sinV;
      positions.push(x, y, z);
      normals.push(nx, ny, nz);
    }
  }

  for (let i = 0; i < majorSegments; i += 1) {
    for (let j = 0; j < minorSegments; j += 1) {
      const first = i * (minorSegments + 1) + j;
      const second = first + minorSegments + 1;
      indices.push(first, second, first + 1, second, second + 1, first + 1);
    }
  }

  return { positions, normals, indices };
}

function normalizeVector(vector) {
  const length = Math.hypot(vector[0], vector[1], vector[2]) || 1;
  return [vector[0] / length, vector[1] / length, vector[2] / length];
}

function hexToRgb(hex) {
  const normalized = hex.replace("#", "");
  const value = parseInt(normalized, 16);
  return [
    ((value >> 16) & 255) / 255,
    ((value >> 8) & 255) / 255,
    (value & 255) / 255
  ];
}

function scaleColor(color, factor) {
  return color.map((channel) => Math.max(0, Math.min(1, channel * factor)));
}

function mixColor(color, target, amount) {
  return color.map((channel, index) => channel + (target[index] - channel) * amount);
}

function mat4Identity() {
  return [
    1, 0, 0, 0,
    0, 1, 0, 0,
    0, 0, 1, 0,
    0, 0, 0, 1
  ];
}

function mat4Multiply(a, b) {
  const out = new Array(16);

  for (let row = 0; row < 4; row += 1) {
    for (let col = 0; col < 4; col += 1) {
      out[col * 4 + row] =
        a[0 * 4 + row] * b[col * 4 + 0] +
        a[1 * 4 + row] * b[col * 4 + 1] +
        a[2 * 4 + row] * b[col * 4 + 2] +
        a[3 * 4 + row] * b[col * 4 + 3];
    }
  }

  return out;
}

function mat4Translate(matrix, value) {
  const translation = mat4Identity();
  translation[12] = value[0];
  translation[13] = value[1];
  translation[14] = value[2];
  return mat4Multiply(matrix, translation);
}

function mat4Scale(matrix, value) {
  const scale = mat4Identity();
  scale[0] = value[0];
  scale[5] = value[1];
  scale[10] = value[2];
  return mat4Multiply(matrix, scale);
}

function mat4RotateX(matrix, angle) {
  const rotation = mat4Identity();
  const c = Math.cos(angle);
  const s = Math.sin(angle);
  rotation[5] = c;
  rotation[6] = s;
  rotation[9] = -s;
  rotation[10] = c;
  return mat4Multiply(matrix, rotation);
}

function mat4RotateY(matrix, angle) {
  const rotation = mat4Identity();
  const c = Math.cos(angle);
  const s = Math.sin(angle);
  rotation[0] = c;
  rotation[2] = -s;
  rotation[8] = s;
  rotation[10] = c;
  return mat4Multiply(matrix, rotation);
}

function mat4RotateZ(matrix, angle) {
  const rotation = mat4Identity();
  const c = Math.cos(angle);
  const s = Math.sin(angle);
  rotation[0] = c;
  rotation[1] = s;
  rotation[4] = -s;
  rotation[5] = c;
  return mat4Multiply(matrix, rotation);
}

function mat4Perspective(fov, aspect, near, far) {
  const f = 1 / Math.tan(fov / 2);
  const rangeInv = 1 / (near - far);

  return [
    f / aspect, 0, 0, 0,
    0, f, 0, 0,
    0, 0, (near + far) * rangeInv, -1,
    0, 0, near * far * rangeInv * 2, 0
  ];
}

function mat4LookAt(eye, center, up) {
  const zAxis = normalizeVector([
    eye[0] - center[0],
    eye[1] - center[1],
    eye[2] - center[2]
  ]);
  const xAxis = normalizeVector(cross(up, zAxis));
  const yAxis = cross(zAxis, xAxis);

  return [
    xAxis[0], yAxis[0], zAxis[0], 0,
    xAxis[1], yAxis[1], zAxis[1], 0,
    xAxis[2], yAxis[2], zAxis[2], 0,
    -dot(xAxis, eye), -dot(yAxis, eye), -dot(zAxis, eye), 1
  ];
}

function mat3NormalFromMat4(matrix) {
  const a00 = matrix[0];
  const a01 = matrix[1];
  const a02 = matrix[2];
  const a10 = matrix[4];
  const a11 = matrix[5];
  const a12 = matrix[6];
  const a20 = matrix[8];
  const a21 = matrix[9];
  const a22 = matrix[10];

  const b01 = a22 * a11 - a12 * a21;
  const b11 = -a22 * a10 + a12 * a20;
  const b21 = a21 * a10 - a11 * a20;
  let determinant = a00 * b01 + a01 * b11 + a02 * b21;

  if (!determinant) {
    return [
      a00, a01, a02,
      a10, a11, a12,
      a20, a21, a22
    ];
  }

  determinant = 1 / determinant;

  return [
    b01 * determinant,
    (-a22 * a01 + a02 * a21) * determinant,
    (a12 * a01 - a02 * a11) * determinant,
    b11 * determinant,
    (a22 * a00 - a02 * a20) * determinant,
    (-a12 * a00 + a02 * a10) * determinant,
    b21 * determinant,
    (-a21 * a00 + a01 * a20) * determinant,
    (a11 * a00 - a01 * a10) * determinant
  ];
}

function cross(a, b) {
  return [
    a[1] * b[2] - a[2] * b[1],
    a[2] * b[0] - a[0] * b[2],
    a[0] * b[1] - a[1] * b[0]
  ];
}

function dot(a, b) {
  return a[0] * b[0] + a[1] * b[1] + a[2] * b[2];
}

export const DigitalTwinAvatar = Object.freeze({ mount });

if (typeof window !== "undefined") {
  window.DigitalTwinAvatar = DigitalTwinAvatar;
}
