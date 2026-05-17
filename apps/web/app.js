const typeMeta = {
  one_sentence_summary: { label: "One Sentence", short: "1", color: "#78cfa4", soft: "#e7f6ee" },
  background: { label: "Background", short: "B", color: "#75aadb", soft: "#e8f3fb" },
  problem: { label: "Problem", short: "P", color: "#4f91d1", soft: "#e8f3fb" },
  core_idea: { label: "Core Idea", short: "C", color: "#78cfa4", soft: "#e7f6ee" },
  method: { label: "Method", short: "M", color: "#55b783", soft: "#e7f6ee" },
  architecture: { label: "Architecture", short: "A", color: "#58bfa6", soft: "#e7f6ee" },
  formula: { label: "Formula", short: "F", color: "#8f82c8", soft: "#f0eef9" },
  experiment: { label: "Experiment", short: "E", color: "#f2a64b", soft: "#fff4d9" },
  result: { label: "Result", short: "R", color: "#e1a837", soft: "#fff4d9" },
  limitation: { label: "Limitation", short: "L", color: "#e97866", soft: "#fdece8" },
  future_work: { label: "Future Work", short: "N", color: "#6f7a76", soft: "#eef1ef" },
  personal_insight: { label: "Insight", short: "I", color: "#d9b948", soft: "#fff4d9" },
};

const demoCards = [
  {
    id: "card_one_sentence",
    type: "one_sentence_summary",
    title: "Latent dynamics for robot planning",
    summary: "这篇论文把机器人观测压缩到 latent space，并在该空间中预测动作造成的未来状态变化。",
    why: "一句话卡必须帮助读者马上判断这篇论文是不是和自己的研究有关。",
    details: ["输入是 observation 与 action。", "输出是未来 latent state。", "核心用途是 planning，而不只是表征学习。"],
    evidence: { page: "p.1", section: "Abstract", quote: "We learn action-conditioned latent dynamics for planning from high-dimensional observations." },
    tags: ["world model", "robot planning"],
    confidence: 0.9,
  },
  {
    id: "card_problem_action",
    type: "problem",
    title: "视觉理解不能直接支持控制",
    summary: "现有视觉模型能理解当前图像，但没有显式建模动作执行后环境会如何变化。",
    why: "机器人需要预测 action effect，否则模型很难用于闭环规划。",
    details: ["问题不是识别物体，而是预测动作后果。", "静态表征和控制目标之间存在断层。"],
    evidence: { page: "p.2", section: "Introduction", quote: "Static visual representations do not capture how candidate actions change future states." },
    tags: ["problem", "control", "action effect"],
    confidence: 0.88,
  },
  {
    id: "card_method_dynamics",
    type: "method",
    title: "Action-conditioned dynamics 预测下一步 latent",
    summary: "核心模块接收当前 latent state 和 action，预测下一个 latent state。",
    why: "动作被放进动力学模型后，系统才能比较不同候选动作的后果。",
    details: ["transition 输入为 z_t 与 a_t。", "输出为预测的 z_t+1。", "多步 rollout 可用于 MPC 或策略评估。"],
    evidence: { page: "p.4", section: "Method", quote: "The transition model predicts next latent states conditioned on the current latent and action." },
    tags: ["dynamics", "action-conditioned", "rollout"],
    confidence: 0.93,
  },
  {
    id: "card_formula_transition",
    type: "formula",
    title: "Transition objective 约束 latent rollout",
    summary: "训练目标让预测 latent 接近真实下一步 latent，同时保持规划相关信息。",
    why: "公式卡应该解释每个符号在系统里负责什么，而不是只抄公式。",
    details: ["z_t 表示当前 latent。", "a_t 表示动作输入。", "loss 约束预测状态和目标状态之间的距离。"],
    evidence: { page: "p.5", section: "Method", quote: "We minimize a transition loss between predicted and encoded next latent states." },
    tags: ["formula", "objective"],
    confidence: 0.76,
  },
  {
    id: "card_experiment_benchmark",
    type: "experiment",
    title: "Manipulation benchmark 检验规划效果",
    summary: "实验在多个机器人操作任务上比较 imitation learning、model-free RL 和 world model 方法。",
    why: "这个维度能判断论文贡献是否真正转化为控制性能。",
    details: ["任务包含抓取、推拉和目标到达。", "评价指标包括 success rate 与 rollout error。", "baseline 覆盖无模型和模仿学习方法。"],
    evidence: { page: "p.6", section: "Experiments", quote: "We evaluate on manipulation benchmarks against imitation learning and model-free RL baselines." },
    tags: ["benchmark", "baseline", "success rate"],
    confidence: 0.84,
  },
  {
    id: "card_limitation_rollout",
    type: "limitation",
    title: "长时序 rollout 存在误差累积",
    summary: "预测步数增加后，latent trajectory 可能偏离真实动态，进而影响规划质量。",
    why: "这是后续改进最直接的入口，可以引入 uncertainty、replanning 或 object-centric state。",
    details: ["短期预测不代表长期稳定。", "误差会在多步 rollout 中放大。", "可考虑模型不确定性估计。"],
    evidence: { page: "p.8", section: "Discussion", quote: "Long rollouts remain sensitive to compounding model errors." },
    tags: ["limitation", "uncertainty", "long horizon"],
    confidence: 0.79,
  },
  {
    id: "card_insight_research",
    type: "personal_insight",
    title: "可迁移到 object-centric 3D latent",
    summary: "如果你的方向是具身智能，可以把普通 image latent 替换为 object-centric 3D flow latent。",
    why: "我的研究模式要把论文转成可执行的实验想法，而不是停留在阅读笔记。",
    details: ["用 3D object slot 表达可操作物体。", "用 action-conditioned flow 预测对象运动。", "和 TraceForge pipeline 的交互数据结合。"],
    evidence: { page: "p.4", section: "Method + User profile", quote: "The latent dynamics module can accept alternative latent representations if they preserve control-relevant state." },
    tags: ["my research", "3D", "TraceForge"],
    confidence: 0.67,
  },
];

const demoPaper = {
  id: "paper_world_model_demo",
  title: "Action-Conditioned Latent World Models for Robot Planning",
  meta: "Demo paper · 9 pages · 7 cards · offline fallback",
  memory: {
    folder: "Demo Garden",
    tags: ["world model", "robot planning"],
    reading_status: "reviewing",
    mastery: 72,
    favorite: true,
  },
};

let cards = [...demoCards];
let graphEdges = [
  ["card_problem_action", "card_method_dynamics"],
  ["card_method_dynamics", "card_formula_transition"],
  ["card_method_dynamics", "card_experiment_benchmark"],
  ["card_experiment_benchmark", "card_limitation_rollout"],
  ["card_limitation_rollout", "card_insight_research"],
];

let activePaper = { ...demoPaper };
let library = { folders: [], papers: [] };

const modeCopy = {
  one: {
    title: "一句话模式",
    text: "这篇论文的核心会被压缩成一张 one-sentence card，帮助你判断它和自己方向的关系。",
  },
  three: {
    title: "三分钟模式",
    text: "快速看问题、方法、实验和局限。适合第一次扫读，先建立论文的骨架。",
  },
  ten: {
    title: "十分钟模式",
    text: "按卡片顺序精读：问题 -> 方法 -> 公式/结构 -> 实验 -> 结果 -> 局限。",
  },
  lab: {
    title: "组会模式",
    text: "把卡片直接转成汇报大纲：研究问题、核心贡献、方法流程、实验结果、批判与启发。",
  },
  critical: {
    title: "批判模式",
    text: "优先检查隐藏假设、实验不足、失败场景、缺少的 ablation 和可以延伸的方向。",
  },
};

const state = {
  section: "workspace",
  selectedId: cards[0].id,
  filter: "all",
  view: "cards",
  mode: "one",
  query: "",
  order: cards.map((card) => card.id),
  apiReady: false,
};

function escapeHtml(value) {
  return String(value ?? "")
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

function cardById(id) {
  return cards.find((card) => card.id === id);
}

function metaFor(type) {
  return typeMeta[type] || typeMeta.core_idea;
}

function cssVars(type) {
  const meta = metaFor(type);
  return `--type-color: ${meta.color}; --type-soft: ${meta.soft};`;
}

function normalizeCard(card) {
  const evidence = Array.isArray(card.evidence) ? card.evidence[0] : card.evidence;
  return {
    id: card.card_id || card.id,
    type: card.type || "core_idea",
    title: card.title || "Untitled card",
    summary: card.summary || "",
    why: card.why_it_matters || card.why || "这张卡片是论文知识空间中的一个原子知识单元。",
    details: Array.isArray(card.details) ? card.details : [],
    evidence: {
      page: evidence ? `p.${evidence.page_start || evidence.page || 1}` : "p.?",
      section: evidence?.section || "Unknown section",
      quote: evidence?.quote || "No evidence quote was attached.",
    },
    tags: Array.isArray(card.tags) ? card.tags : [],
    confidence: Number(card.confidence || 0.5),
  };
}

function filteredCards() {
  const query = state.query.trim().toLowerCase();
  return state.order
    .map(cardById)
    .filter(Boolean)
    .filter((card) => state.filter === "all" || card.type === state.filter)
    .filter((card) => {
      if (!query) return true;
      return [card.title, card.summary, card.tags.join(" "), card.type].join(" ").toLowerCase().includes(query);
    });
}

function buildOutline() {
  const preferred = ["one_sentence_summary", "problem", "background", "method", "architecture", "formula", "experiment", "result", "limitation", "personal_insight"];
  return [...cards]
    .sort((a, b) => preferred.indexOf(a.type) - preferred.indexOf(b.type))
    .slice(0, 10)
    .map((card) => [metaFor(card.type).label, card.id]);
}

function updatePaperChrome() {
  document.querySelector("#paperTitle").textContent = activePaper.title;
  document.querySelector("#paperMeta").textContent = activePaper.meta;
  document.querySelectorAll(".nav-tab").forEach((button) => {
    button.classList.toggle("active", button.dataset.section === state.section);
  });
  renderMemoryFields();
}

function render() {
  updatePaperChrome();
  renderOutline();
  renderFilters();
  renderMode();
  renderStage();
  renderEvidence();
}

function renderOutline() {
  const root = document.querySelector("#outlineList");
  root.innerHTML = buildOutline()
    .map(([label, cardId]) => {
      const card = cardById(cardId);
      const active = state.selectedId === cardId ? " active" : "";
      return `<button class="outline-button${active}" type="button" data-card="${escapeHtml(cardId)}">
        <span>${escapeHtml(label)}</span><small>${escapeHtml(card?.evidence.page || "")}</small>
      </button>`;
    })
    .join("");

  root.querySelectorAll("button").forEach((button) => {
    button.addEventListener("click", () => {
      state.selectedId = button.dataset.card;
      render();
    });
  });
}

function renderFilters() {
  const root = document.querySelector("#filterList");
  const counts = cards.reduce((acc, card) => {
    acc[card.type] = (acc[card.type] || 0) + 1;
    return acc;
  }, {});
  const filters = [["all", "All cards", cards.length], ...Object.entries(counts).map(([type, count]) => [type, metaFor(type).label, count])];
  root.innerHTML = filters
    .map(([type, label, count]) => {
      const meta = type === "all" ? { color: "#17201c" } : metaFor(type);
      const active = state.filter === type ? " active" : "";
      return `<button class="filter-button${active}" type="button" data-filter="${escapeHtml(type)}" style="--type-color:${meta.color}">
        <span><span class="filter-dot"></span>${escapeHtml(label)}</span><small>${count}</small>
      </button>`;
    })
    .join("");
  document.querySelector("#cardCount").textContent = `${filteredCards().length} shown`;
  root.querySelectorAll("button").forEach((button) => {
    button.addEventListener("click", () => {
      state.filter = button.dataset.filter;
      render();
    });
  });
}

function renderMode() {
  const copy = modeCopy[state.mode];
  document.querySelector("#modeOutput").innerHTML = `<strong>${escapeHtml(copy.title)}</strong><p>${escapeHtml(copy.text)}</p>`;
  document.querySelectorAll(".mode-button").forEach((button) => {
    button.classList.toggle("active", button.dataset.mode === state.mode);
  });
}

function renderStage() {
  if (state.section === "library") {
    renderLibrary();
    return;
  }
  if (state.section === "review_queue") {
    renderReviewQueue();
    return;
  }
  if (state.section === "settings") {
    renderMemorySettings();
    return;
  }
  document.querySelectorAll(".view-tab").forEach((button) => {
    button.classList.toggle("active", button.dataset.view === state.view);
  });
  if (state.view === "cards") renderCardWall();
  if (state.view === "map") renderMap();
  if (state.view === "timeline") renderTimeline();
  if (state.view === "review") renderReview();
  if (state.view === "compare") renderCompare();
}

function renderMemoryFields() {
  const memory = activePaper.memory || {};
  const folderInput = document.querySelector("#memoryFolder");
  const statusInput = document.querySelector("#memoryStatus");
  const tagsInput = document.querySelector("#memoryTags");
  if (folderInput && document.activeElement !== folderInput) folderInput.value = memory.folder || "Inbox";
  if (statusInput && document.activeElement !== statusInput) statusInput.value = memory.reading_status || "to_review";
  if (tagsInput && document.activeElement !== tagsInput) tagsInput.value = (memory.tags || []).join(", ");
  document.querySelector("#memoryState").textContent = `${memory.mastery || 0}% mastery`;
}

function renderCardWall() {
  const root = document.querySelector("#stageContent");
  root.innerHTML = `<div class="card-wall">${filteredCards().map(cardTemplate).join("")}</div>`;
  root.querySelectorAll(".knowledge-card").forEach((cardEl) => {
    cardEl.addEventListener("click", () => {
      state.selectedId = cardEl.dataset.card;
      render();
    });
    cardEl.addEventListener("dragstart", () => {
      cardEl.classList.add("dragging");
      cardEl.dataset.dragging = "true";
    });
    cardEl.addEventListener("dragend", () => {
      cardEl.classList.remove("dragging");
      delete cardEl.dataset.dragging;
    });
    cardEl.addEventListener("dragover", (event) => event.preventDefault());
    cardEl.addEventListener("drop", (event) => {
      event.preventDefault();
      const dragging = document.querySelector("[data-dragging='true']");
      if (!dragging || dragging === cardEl) return;
      const from = state.order.indexOf(dragging.dataset.card);
      const to = state.order.indexOf(cardEl.dataset.card);
      const [moved] = state.order.splice(from, 1);
      state.order.splice(to, 0, moved);
      render();
    });
  });
}

function cardTemplate(card) {
  const meta = metaFor(card.type);
  const selected = state.selectedId === card.id ? " selected" : "";
  return `<article class="knowledge-card${selected}" draggable="true" data-card="${escapeHtml(card.id)}" style="${cssVars(card.type)}">
    <div class="card-head">
      <div>
        <div class="card-kicker">
          <span class="type-mark">${escapeHtml(meta.short)}</span>
          <span class="card-type">${escapeHtml(meta.label)}</span>
        </div>
        <h2>${escapeHtml(card.title)}</h2>
      </div>
      <button class="icon-action" type="button" title="Favorite card" aria-label="Favorite card">☆</button>
    </div>
    <p>${escapeHtml(card.summary)}</p>
    <div class="why-block">${escapeHtml(card.why)}</div>
    <div class="tag-row">${card.tags.map((tag) => `<span class="tag">${escapeHtml(tag)}</span>`).join("")}</div>
    <div class="card-footer">
      <span class="confidence">${Math.round(card.confidence * 100)}% confidence</span>
      <span class="confidence">${escapeHtml(card.evidence.page)} · ${escapeHtml(card.evidence.section)}</span>
    </div>
  </article>`;
}

function layoutNodes() {
  const ordered = filteredCards().slice(0, 12);
  return ordered.map((card, index) => {
    const columns = Math.min(4, Math.max(2, Math.ceil(Math.sqrt(ordered.length))));
    const col = index % columns;
    const row = Math.floor(index / columns);
    return {
      cardId: card.id,
      x: 5 + col * (86 / Math.max(columns - 1, 1)),
      y: 8 + row * 24,
    };
  });
}

function renderMap() {
  const root = document.querySelector("#stageContent");
  const nodes = layoutNodes();
  const visibleIds = new Set(nodes.map((node) => node.cardId));
  const lines = graphEdges
    .filter(([fromId, toId]) => visibleIds.has(fromId) && visibleIds.has(toId))
    .map(([fromId, toId]) => {
      const from = nodes.find((node) => node.cardId === fromId);
      const to = nodes.find((node) => node.cardId === toId);
      if (!from || !to) return "";
      return `<line class="map-line" x1="${from.x + 8}%" y1="${from.y + 6}%" x2="${to.x + 8}%" y2="${to.y + 6}%" />`;
    })
    .join("");
  const nodeHtml = nodes
    .map((node) => {
      const card = cardById(node.cardId);
      const meta = metaFor(card.type);
      return `<button class="map-node" type="button" data-card="${escapeHtml(card.id)}" style="left:${node.x}%;top:${node.y}%;${cssVars(card.type)}">
        <strong>${escapeHtml(card.title)}</strong>
        <span>${escapeHtml(meta.label)} · ${escapeHtml(card.evidence.page)}</span>
      </button>`;
    })
    .join("");
  root.innerHTML = `<div class="map-wrap">
    <svg class="map-lines" aria-hidden="true">${lines}</svg>
    ${nodeHtml}
  </div>`;
  root.querySelectorAll(".map-node").forEach((node) => {
    node.addEventListener("click", () => {
      state.selectedId = node.dataset.card;
      renderEvidence();
    });
  });
}

function renderTimeline() {
  const root = document.querySelector("#stageContent");
  root.innerHTML = `<div class="timeline">${filteredCards()
    .map((card) => {
      const meta = metaFor(card.type);
      return `<article class="timeline-item" data-card="${escapeHtml(card.id)}" style="${cssVars(card.type)}">
        <div><span class="type-mark">${escapeHtml(meta.short)}</span><p class="meta-line">${escapeHtml(meta.label)}<br>${escapeHtml(card.evidence.page)}</p></div>
        <div><strong>${escapeHtml(card.title)}</strong><p>${escapeHtml(card.summary)}</p></div>
      </article>`;
    })
    .join("")}</div>`;
  root.querySelectorAll(".timeline-item").forEach((item) => {
    item.addEventListener("click", () => {
      state.selectedId = item.dataset.card;
      render();
    });
  });
}

function renderReview() {
  const root = document.querySelector("#stageContent");
  const card = cardById(state.selectedId) || cards[0];
  const question =
    card.type === "method"
      ? `为什么「${card.title}」对这篇论文重要？`
      : `请用自己的话复述：${card.title}`;
  root.innerHTML = `<div class="review-layout">
    <article class="review-card" style="${cssVars(card.type)}">
      <span class="type-mark">${escapeHtml(metaFor(card.type).short)}</span>
      <p class="review-question">${escapeHtml(question)}</p>
      <div class="choice-list">
        <button class="choice-button" type="button">${escapeHtml(card.summary)}</button>
        <button class="choice-button" type="button">这是无关的实现细节。</button>
        <button class="choice-button" type="button">这是引用格式问题。</button>
        <button class="choice-button" type="button">这只能说明 UI 设计。</button>
      </div>
      <div class="review-actions">
        <button type="button" data-memory="mastered">已掌握</button>
        <button type="button" data-memory="fuzzy">模糊</button>
        <button type="button" data-memory="missed">完全不会</button>
        <button type="button" data-memory="reread">重读原文</button>
      </div>
    </article>
    <aside class="review-stats">
      <div class="section-heading"><span>Today</span><small>${cards.length} cards</small></div>
      <dl>
        <div><dt>掌握度</dt><dd>72%</dd></div>
        <div><dt>薄弱点</dt><dd>${escapeHtml(metaFor(card.type).label)}</dd></div>
        <div><dt>下次复习</dt><dd>明天</dd></div>
      </dl>
    </aside>
  </div>`;
  root.querySelectorAll("[data-memory]").forEach((button) => {
    button.addEventListener("click", async () => {
      const stateName = button.dataset.memory;
      if (state.apiReady && activePaper.id) {
        try {
          const response = await fetch(`/api/papers/${activePaper.id}/review`, {
            method: "POST",
            headers: { "Content-Type": "application/json" },
            body: JSON.stringify({ card_id: card.id, state: stateName }),
          });
          const data = await response.json();
          if (data.memory) {
            activePaper.memory = data.memory;
            await refreshLibrary();
          }
        } catch {
          // The visible review state still updates locally.
        }
      }
      document.querySelector("#modeOutput").innerHTML = `<strong>复习状态已更新</strong><p>${escapeHtml(card.title)} 已标记为 ${escapeHtml(button.textContent)}，这会影响个人库中的 mastery。</p>`;
      renderMemoryFields();
    });
  });
}

function renderCompare() {
  const root = document.querySelector("#stageContent");
  const candidate = library.papers.find((paper) => paper.paper_id && paper.paper_id !== activePaper.id && paper.status !== "demo");
  const byType = (type) => cards.find((card) => card.type === type)?.summary || "No strong card found.";
  const rows = [
    ["解决问题", byType("problem"), candidate ? "点击下方按钮生成真实对比。" : "上传第二篇论文后可生成真实对比。"],
    ["核心方法", byType("method"), candidate ? candidate.title : "对比论文的方法卡会显示在这里。"],
    ["实验", byType("experiment"), "PaperBloom 会从两篇论文的 experiment cards 中对齐比较。"],
    ["局限", byType("limitation"), "PaperBloom 会从 limitation cards 中对齐比较。"],
  ];
  root.innerHTML = `<div class="compare-table-wrap">
    ${candidate ? `<button class="primary-action" id="compareLibraryButton" type="button">Compare with ${escapeHtml(candidate.title)}</button>` : ""}
    <table class="compare-table">
      <thead><tr><th>维度</th><th>Current Paper</th><th>Paper B</th></tr></thead>
      <tbody>${rows.map((row) => `<tr><td>${escapeHtml(row[0])}</td><td>${escapeHtml(row[1])}</td><td>${escapeHtml(row[2])}</td></tr>`).join("")}</tbody>
    </table>
  </div>`;
  document.querySelector("#compareLibraryButton")?.addEventListener("click", async () => {
    const response = await fetch("/api/compare", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify({ paper_ids: [activePaper.id, candidate.paper_id] }),
    });
    const data = await response.json();
    const rows = data.dimensions || [];
    root.innerHTML = `<div class="compare-table-wrap">
      <table class="compare-table">
        <thead><tr><th>维度</th><th>Current Paper</th><th>${escapeHtml(candidate.title)}</th></tr></thead>
        <tbody>${rows
          .map((row) => `<tr><td>${escapeHtml(row.dimension)}</td><td>${escapeHtml(row.paper_a)}</td><td>${escapeHtml(row.paper_b)}</td></tr>`)
          .join("")}</tbody>
      </table>
    </div>`;
  });
}

function renderLibrary() {
  document.querySelectorAll(".view-tab").forEach((button) => button.classList.remove("active"));
  const root = document.querySelector("#stageContent");
  if (!library.folders.length) {
    root.innerHTML = `<div class="folder-band"><strong>Memory Library is empty</strong><p>上传第一篇 PDF 后，它的卡片、证据、复习状态和文件夹信息会保存在本地个人库。</p></div>`;
    return;
  }
  root.innerHTML = `<div class="library-grid">${library.folders
    .map(
      (folder) => `<section class="folder-band">
        <div class="folder-header">
          <div><strong>${escapeHtml(folder.name)}</strong><p class="meta-line">${folder.paper_count} papers · ${folder.card_count} cards</p></div>
          <button class="icon-action" type="button" title="Folder">□</button>
        </div>
        <div class="paper-list">${folder.papers.map(paperMemoryCard).join("")}</div>
      </section>`,
    )
    .join("")}</div>`;
  root.querySelectorAll("[data-paper]").forEach((button) => {
    button.addEventListener("click", async () => {
      state.section = "workspace";
      state.view = "cards";
      await loadPaper(button.dataset.paper);
    });
  });
}

function paperMemoryCard(paper) {
  const progress = Math.max(0, Math.min(100, Number(paper.mastery || 0)));
  return `<button class="paper-memory-card" type="button" data-paper="${escapeHtml(paper.paper_id)}">
    <strong>${escapeHtml(paper.title)}</strong>
    <p class="meta-line">${escapeHtml(paper.reading_status || "to_review")} · ${paper.card_count || 0} cards · ${paper.section_count || 0} sections</p>
    <div class="tag-row">${(paper.tags || []).slice(0, 4).map((tag) => `<span class="tag">${escapeHtml(tag)}</span>`).join("")}</div>
    <div class="memory-progress" style="--progress:${progress}%"><span></span></div>
    <p class="meta-line">${progress}% mastery · ${escapeHtml(paper.folder || "Inbox")}</p>
  </button>`;
}

function renderReviewQueue() {
  document.querySelectorAll(".view-tab").forEach((button) => button.classList.remove("active"));
  const root = document.querySelector("#stageContent");
  const queue = (library.papers.length ? library.papers : [activePaper]).filter((paper) => Number(paper.mastery || 0) < 85);
  root.innerHTML = `<div class="review-queue">
    <section class="folder-band">
      <div class="folder-header">
        <div><strong>Review Queue</strong><p class="meta-line">${queue.length} papers need review</p></div>
      </div>
      <div class="paper-list">${queue.map(paperMemoryCard).join("")}</div>
    </section>
  </div>`;
  root.querySelectorAll("[data-paper]").forEach((button) => {
    button.addEventListener("click", async () => {
      state.section = "workspace";
      state.view = "review";
      await loadPaper(button.dataset.paper);
    });
  });
}

function renderMemorySettings() {
  document.querySelectorAll(".view-tab").forEach((button) => button.classList.remove("active"));
  const root = document.querySelector("#stageContent");
  const memory = activePaper.memory || {};
  root.innerHTML = `<div class="folder-band">
    <strong>Paper Memory</strong>
    <p class="meta-line">当前论文会保存在本地个人库。你可以把不同方向的论文放进不同 folder，例如 World Models、Diffusion Policy、Survey、Robotics。</p>
    <table class="compare-table">
      <tbody>
        <tr><td>Folder</td><td>${escapeHtml(memory.folder || "Inbox")}</td></tr>
        <tr><td>Tags</td><td>${escapeHtml((memory.tags || []).join(", ") || "No tags")}</td></tr>
        <tr><td>Status</td><td>${escapeHtml(memory.reading_status || "to_review")}</td></tr>
        <tr><td>Mastery</td><td>${Number(memory.mastery || 0)}%</td></tr>
        <tr><td>Last reviewed</td><td>${escapeHtml(memory.last_reviewed_at || "Not reviewed yet")}</td></tr>
      </tbody>
    </table>
  </div>`;
}

function renderEvidence() {
  const card = cardById(state.selectedId) || cards[0];
  const meta = metaFor(card.type);
  document.querySelector("#confidenceLabel").textContent = `${Math.round(card.confidence * 100)}% confidence`;
  const panel = document.querySelector("#evidencePanel");
  panel.setAttribute("style", cssVars(card.type));
  panel.innerHTML = `<div class="card-kicker">
      <span class="type-mark">${escapeHtml(meta.short)}</span>
      <span class="card-type">${escapeHtml(meta.label)}</span>
    </div>
    <h2>${escapeHtml(card.title)}</h2>
    <p>${escapeHtml(card.summary)}</p>
    <ul class="detail-list">${card.details.map((detail) => `<li>${escapeHtml(detail)}</li>`).join("")}</ul>
    <p class="quote">${escapeHtml(card.evidence.quote)}</p>
    <p class="meta-line">${escapeHtml(card.evidence.page)} · ${escapeHtml(card.evidence.section)}</p>`;
}

function setPipeline(status, steps, activeIndex = steps.length) {
  document.querySelector("#pipelineState").textContent = status;
  document.querySelector("#pipelineSteps").innerHTML = steps
    .map((step, index) => {
      const klass = index < activeIndex ? "done" : index === activeIndex ? "active" : "";
      return `<li class="${klass}">${escapeHtml(step)}</li>`;
    })
    .join("");
}

async function loadPaper(paperId) {
  const [paperRes, cardsRes, graphRes] = await Promise.all([
    fetch(`/api/papers/${paperId}`),
    fetch(`/api/papers/${paperId}/cards`),
    fetch(`/api/papers/${paperId}/graph`),
  ]);
  if (!paperRes.ok || !cardsRes.ok || !graphRes.ok) throw new Error("Could not load paper.");
  const paper = await paperRes.json();
  const cardsJson = await cardsRes.json();
  const graphJson = await graphRes.json();
  cards = cardsJson.cards.map(normalizeCard);
  graphEdges = (graphJson.edges || [])
    .map((edge) => [edge.source_card_id, edge.target_card_id])
    .filter(([source, target]) => source && target);
  activePaper = {
    id: paper.paper_id || paperId,
    title: paper.title || "Untitled paper",
    meta: `${paper.sections?.length || 0} sections · ${cards.length} cards · API connected`,
    memory: paper.memory || {
      folder: "Inbox",
      tags: [],
      reading_status: "to_review",
      mastery: 0,
      favorite: false,
    },
  };
  state.selectedId = cards[0]?.id;
  state.order = cards.map((card) => card.id);
  state.filter = "all";
  state.apiReady = true;
  setPipeline("ready", ["PDF seed planted", "Parsing sections", "Extracting ideas", "Growing cards", "Building knowledge map"], 5);
  await refreshLibrary();
  render();
}

async function refreshLibrary() {
  if (!state.apiReady) return;
  try {
    const response = await fetch("/api/library");
    if (!response.ok) throw new Error("library unavailable");
    library = await response.json();
  } catch {
    library = { folders: [], papers: [] };
  }
}

async function bootFromApi() {
  try {
    const health = await fetch("/api/health");
    if (!health.ok) throw new Error("API unavailable");
    state.apiReady = true;
    await refreshLibrary();
    const firstRealPaper = (library.papers || []).find((paper) => paper.status !== "demo");
    if (firstRealPaper?.paper_id) {
      await loadPaper(firstRealPaper.paper_id);
      return;
    }
    activePaper.meta = "Demo paper · API connected · upload a PDF to generate real cards";
    setPipeline("ready", ["PDF seed planted", "Parsing sections", "Extracting ideas", "Growing cards", "Building knowledge map"], 5);
  } catch {
    state.apiReady = false;
    activePaper.meta = "Demo paper · offline fallback · start the API for real uploads";
    setPipeline("offline", ["Static demo loaded", "Start API to upload PDFs"], 1);
  }
  render();
}

document.querySelectorAll(".view-tab").forEach((button) => {
  button.addEventListener("click", () => {
    state.section = "workspace";
    state.view = button.dataset.view;
    render();
  });
});

document.querySelectorAll(".nav-tab").forEach((button) => {
  button.addEventListener("click", async () => {
    state.section = button.dataset.section;
    if (state.section === "library" || state.section === "review_queue") {
      await refreshLibrary();
    }
    render();
  });
});

document.querySelectorAll(".mode-button").forEach((button) => {
  button.addEventListener("click", () => {
    state.mode = button.dataset.mode;
    renderMode();
  });
});

document.querySelector("#cardSearch").addEventListener("input", (event) => {
  state.query = event.target.value;
  renderFilters();
  renderStage();
});

document.querySelector("#askButton").addEventListener("click", async () => {
  const card = cardById(state.selectedId) || cards[0];
  const question = document.querySelector("#askInput").value.trim() || "这张卡片的核心是什么？";
  if (state.apiReady && activePaper.id) {
    try {
      const response = await fetch(`/api/papers/${activePaper.id}/ask`, {
        method: "POST",
        headers: { "Content-Type": "application/json" },
        body: JSON.stringify({ question, card_id: card.id }),
      });
      const data = await response.json();
      document.querySelector("#askAnswer").textContent = data.answer || "没有生成回答。";
      return;
    } catch {
      // Fall through to local answer.
    }
  }
  document.querySelector("#askAnswer").textContent = `基于当前证据：${card.summary} 证据位置：${card.evidence.page} ${card.evidence.section}。`;
});

document.querySelector("#saveMemoryButton").addEventListener("click", async () => {
  if (!state.apiReady || !activePaper.id || activePaper.id === "paper_world_model_demo") {
    document.querySelector("#memoryState").textContent = "demo only";
    return;
  }
  const changes = {
    folder: document.querySelector("#memoryFolder").value.trim() || "Inbox",
    reading_status: document.querySelector("#memoryStatus").value,
    tags: document.querySelector("#memoryTags").value,
  };
  try {
    const response = await fetch(`/api/papers/${activePaper.id}/memory`, {
      method: "PATCH",
      headers: { "Content-Type": "application/json" },
      body: JSON.stringify(changes),
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Save failed");
    activePaper.memory = data.memory;
    await refreshLibrary();
    document.querySelector("#memoryState").textContent = "saved";
    render();
  } catch (error) {
    document.querySelector("#memoryState").textContent = error.message;
  }
});

document.querySelector("#paperInput").addEventListener("change", async (event) => {
  const file = event.target.files?.[0];
  if (!file) return;
  const steps = ["PDF seed planted", "Parsing sections", "Extracting ideas", "Growing cards", "Building knowledge map"];
  setPipeline("processing", steps, 1);

  if (!state.apiReady) {
    activePaper.meta = "API is not running. Start PaperBloom backend, then upload again.";
    render();
    return;
  }

  try {
    setPipeline("uploading", steps, 1);
    const response = await fetch("/api/papers/upload", {
      method: "POST",
      headers: {
        "Content-Type": "application/pdf",
        "X-Filename": encodeURIComponent(file.name),
        "X-Research-Profile": encodeURIComponent(document.querySelector("#noteInput").value.trim()),
        "X-Folder": encodeURIComponent(document.querySelector("#uploadFolder").value.trim() || "Inbox"),
        "X-Tags": encodeURIComponent(document.querySelector("#uploadTags").value.trim()),
      },
      body: file,
    });
    const data = await response.json();
    if (!response.ok) throw new Error(data.detail || "Upload failed.");
    setPipeline("loading", steps, 4);
    await loadPaper(data.paper_id);
  } catch (error) {
    setPipeline("failed", [...steps, error.message], steps.length);
  }
});

render();
bootFromApi();
