<script setup lang="ts">
import { computed, nextTick, onMounted, onBeforeUnmount, ref, watch } from "vue";
import { useRouter } from "vue-router";

import { useAuthStore } from "@/stores/auth";
import { useResumeStore } from "@/stores/resume";

const router = useRouter();
const auth = useAuthStore();
const resume = useResumeStore();

const editorEl = ref<HTMLDivElement | null>(null);
const lastSavedAt = ref<number | null>(null);
const dirty = ref(false);
const capturedImageUrl = ref('');

let autosaveTimer: number | null = null;

const moduleManagerOpen = ref(false);
const fileInputEl = ref<HTMLInputElement | null>(null);

type ModuleDef = {
  id: string;
  label: string;
  required?: boolean;
};

const fixedModules: ModuleDef[] = [
  { id: "basic", label: "基本信息", required: true },
  { id: "avatar", label: "头像" },
  { id: "intent", label: "求职意向" },
  { id: "education", label: "教育背景" },
  { id: "experience", label: "工作经验" },
  { id: "skills", label: "技能特长" },
  { id: "hobbies", label: "兴趣爱好" },
  { id: "internship", label: "实习经验" },
  { id: "campus", label: "校园经历" },
  { id: "projects", label: "项目经验" },
  { id: "awards", label: "荣誉奖项" },
  { id: "self", label: "自我评价" },
  { id: "cert", label: "报考信息" },
  { id: "cover", label: "封面" },
];

const savingText = computed(() => {
  if (resume.saving) return "保存中…";
  if (dirty.value) return "未保存";
  if (lastSavedAt.value) return `已保存 ${new Date(lastSavedAt.value).toLocaleTimeString()}`;
  return "保存";
});

const moduleState = computed(() => {
  const root = editorEl.value;
  const result: Record<string, boolean> = {};
  for (const m of fixedModules) {
    const el = root?.querySelector<HTMLElement>(`[data-module-id="${m.id}"]`) ?? null;
    result[m.id] = Boolean(el) && el?.dataset.hidden !== "1";
  }
  return result;
});

function getEditorHtml(): string {
  return editorEl.value?.innerHTML ?? "";
}

function setEditorHtml(html: string) {
  if (!editorEl.value) return;
  editorEl.value.innerHTML = html || "";
}

function scheduleAutosave() {
  dirty.value = true;
  if (autosaveTimer) window.clearTimeout(autosaveTimer);
  autosaveTimer = window.setTimeout(async () => {
    try {
      await resume.save(getEditorHtml());
      dirty.value = false;
      lastSavedAt.value = Date.now();
    } catch {
      // keep dirty flag; error is shown via store
    }
  }, 900);
}

async function manualSave() {
  try {
    await resume.save(getEditorHtml());
    dirty.value = false;
    lastSavedAt.value = Date.now();
  } catch {
    // error shown via store
  }
}

function cmd(command: string, value?: string) {
  editorEl.value?.focus();
  // document.execCommand is deprecated but widely supported and good enough for a minimal demo editor
  document.execCommand(command, false, value);
  scheduleAutosave();
}

function toggleModule(id: string, enabled: boolean) {
  const root = editorEl.value;
  if (!root) return;
  const existing = root.querySelector<HTMLElement>(`[data-module-id="${id}"]`);
  if (enabled) {
    if (existing) {
      existing.dataset.hidden = "0";
      existing.style.display = "";
    } else {
      // insert a module if missing
      insertModule(id);
    }
  } else {
    if (!existing) return;
    existing.dataset.hidden = "1";
    existing.style.display = "none";
  }
  scheduleAutosave();
}

function insertModule(id: string) {
  editorEl.value?.focus();
  const html = moduleTemplate(id);
  document.execCommand("insertHTML", false, html);
  scheduleAutosave();
}

function insertSection(title = "新章节") {
  editorEl.value?.focus();
  const html =
    `<div class="section">` +
    `<div class="section-title" contenteditable="true">${escapeHtml(title)}</div>` +
    `<div class="section-body"><div class="p" contenteditable="true">在这里输入内容…</div></div>` +
    `</div>`;
  document.execCommand("insertHTML", false, html);
  scheduleAutosave();
}

function escapeHtml(s: string) {
  return s.replaceAll("&", "&amp;").replaceAll("<", "&lt;").replaceAll(">", "&gt;").replaceAll('"', "&quot;");
}

function moduleTemplate(id: string): string {
  const title = fixedModules.find((m) => m.id === id)?.label ?? "新模块";
  if (id === "avatar") {
    return (
      `<div class="section" data-module-id="avatar">` +
      `<div class="section-title" contenteditable="true">头像</div>` +
      `<div class="section-body"><div class="avatar-box" contenteditable="false">` +
      `<div class="avatar-placeholder">点击“添加图片”插入头像</div>` +
      `</div></div></div>`
    );
  }
  if (id === "cover") {
    return (
      `<div class="section" data-module-id="cover">` +
      `<div class="section-title" contenteditable="true">封面</div>` +
      `<div class="section-body"><div class="p" contenteditable="true">封面信息（标题/姓名/一句话）…</div></div>` +
      `</div>`
    );
  }
  return (
    `<div class="section" data-module-id="${escapeHtml(id)}">` +
    `<div class="section-title" contenteditable="true">${escapeHtml(title)}</div>` +
    `<div class="section-body"><div class="p" contenteditable="true">在这里输入内容…</div></div>` +
    `</div>`
  );
}

function addTextBlock() {
  editorEl.value?.focus();
  document.execCommand(
    "insertHTML",
    false,
    `<div class="p" data-custom="text" contenteditable="true">在这里输入文本…</div>`
  );
  scheduleAutosave();
}

function pickImage() {
  fileInputEl.value?.click();
}

onMounted(async () => {
  await resume.load();
  await nextTick();
  setEditorHtml(resume.html);
  dirty.value = false;
});

watch(
  () => resume.html,
  async (v) => {
    // If store updates from server (e.g. login on another tab), sync editor only when not dirty
    if (dirty.value) return;
    await nextTick();
    setEditorHtml(v);
  }
);

onBeforeUnmount(() => {
  if (autosaveTimer) window.clearTimeout(autosaveTimer);
});

</script>

<template>
  <div class="shell">
    <header class="topbar">
      <div class="brand">
        <div class="logo">H</div>
        <div class="name">简历助手</div>
      </div>
      <div class="tabs">
        <button class="tab on" type="button">主题</button>
        <button class="tab" type="button">格式</button>
        <button class="tab" type="button">简历助手</button>
      </div>
      <div class="spacer" />
      <div class="status">{{ savingText }}</div>
      <button class="btn primary" type="button" :disabled="resume.saving" @click="manualSave">保存</button>
      <button class="btn" type="button" @click="auth.logout(router)">退出</button>
    </header>

    <div class="body">
      <aside class="sidebar">
        <button class="sidebtn" type="button" @click="moduleManagerOpen = true">模块管理</button>
        <div class="sep" />
        <button class="sidebtn" type="button" @click="cmd('bold')"><b>B</b></button>
        <button class="sidebtn" type="button" @click="cmd('italic')"><i>I</i></button>
        <button class="sidebtn" type="button" @click="cmd('underline')"><u>U</u></button>
        <div class="sep" />
        <button class="sidebtn" type="button" @click="cmd('insertUnorderedList')">• 列表</button>
        <button class="sidebtn" type="button" @click="cmd('insertOrderedList')">1. 列表</button>
        <div class="sep" />
        <button class="sidebtn" type="button" @click="cmd('undo')">撤销</button>
        <button class="sidebtn" type="button" @click="cmd('redo')">重做</button>
        <div class="sep" />
        <button class="sidebtn" type="button" @click="insertSection('新章节')">+ 章节</button>
      </aside>

      <main class="canvas">
        <p v-if="resume.error" class="banner">{{ resume.error }}</p>
        <p v-if="resume.loading" class="banner">加载中…</p>

        <canvas ref="canvasRef" style="display: none;"></canvas>

        <!-- 可选：展示最新截图预览 -->
        <div v-if="capturedImageUrl" class="preview">
          <p>最新截图：</p>
          <img :src="capturedImageUrl" alt="截图预览" style="max-width: 200px;" />
          <a :href="capturedImageUrl" download="screenshot.png">保存图片</a>
        </div>

      </main>
    </div>

    <div v-if="moduleManagerOpen" class="modal" @click.self="moduleManagerOpen = false">
      <div class="dialog">
        <button class="x" type="button" @click="moduleManagerOpen = false">×</button>
        <div class="dialog-body">
          <div class="col">
            <h3>固定模块</h3>
            <div class="list">
              <div v-for="m in fixedModules" :key="m.id" class="row">
                <div class="label">
                  <span class="name">{{ m.label }}</span>
                  <span v-if="m.required" class="badge">必填</span>
                </div>
                <label class="switch">
                  <input
                    type="checkbox"
                    :checked="moduleState[m.id]"
                    :disabled="m.required"
                    @change="toggleModule(m.id, ($event.target as HTMLInputElement).checked)"
                  />
                  <span class="slider" />
                </label>
              </div>
            </div>
          </div>

          <div class="col sepv" />

          <div class="col">
            <h3>添加自定义内容</h3>
            <div class="actions">
              <button class="bigbtn" type="button" @click="addTextBlock">添加文本</button>
              <button class="bigbtn" type="button" @click="pickImage">添加图片</button>
              <button class="bigbtn" type="button" @click="insertSection('自定义模块')">添加模块</button>
            </div>
            <p class="hint">提示：关闭模块只会“隐藏”，内容仍保留在文档里，重新开启可恢复。</p>
          </div>
        </div>
      </div>
    </div>
  </div>
</template>

<style scoped>
.shell {
  min-height: 100vh;
}

.topbar {
  position: sticky;
  top: 0;
  z-index: 10;
  display: flex;
  align-items: center;
  gap: 0.75rem;
  padding: 0.6rem 0.9rem;
  background: rgba(15, 20, 25, 0.92);
  border-bottom: 1px solid var(--border);
  backdrop-filter: blur(10px);
}

.brand {
  display: flex;
  align-items: center;
  gap: 0.6rem;
}

.logo {
  width: 30px;
  height: 30px;
  border-radius: 8px;
  display: grid;
  place-items: center;
  background: rgba(59, 130, 246, 0.22);
  border: 1px solid rgba(59, 130, 246, 0.5);
  font-weight: 700;
  color: var(--text);
}

.name {
  font-weight: 600;
}

.tabs {
  display: flex;
  gap: 0.25rem;
  margin-left: 0.75rem;
}

.tab {
  border: 1px solid transparent;
  background: transparent;
  color: var(--muted);
  padding: 0.35rem 0.6rem;
  border-radius: 8px;
  cursor: pointer;
  font-size: 0.9rem;
}

.tab.on {
  border-color: var(--border);
  color: var(--text);
  background: rgba(255, 255, 255, 0.04);
}

.spacer {
  flex: 1;
}

.status {
  color: var(--muted);
  font-size: 0.85rem;
  white-space: nowrap;
}

.btn {
  padding: 0.42rem 0.8rem;
  border-radius: 8px;
  border: 1px solid var(--border);
  background: var(--surface);
  color: var(--text);
  cursor: pointer;
  font-size: 0.9rem;
}

.btn:hover {
  border-color: rgba(59, 130, 246, 0.6);
}

.btn.primary {
  background: var(--accent);
  border-color: var(--accent);
  color: #fff;
}

.btn.primary:disabled {
  opacity: 0.65;
  cursor: not-allowed;
}

.body {
  display: grid;
  grid-template-columns: 76px 1fr;
  min-height: calc(100vh - 56px);
}

.sidebar {
  border-right: 1px solid var(--border);
  padding: 0.75rem 0.5rem;
  background: rgba(26, 35, 50, 0.75);
}

.sidebtn {
  width: 100%;
  padding: 0.5rem 0.4rem;
  border-radius: 10px;
  border: 1px solid var(--border);
  background: transparent;
  color: var(--text);
  cursor: pointer;
  margin-bottom: 0.5rem;
  font-size: 0.85rem;
}

.sidebtn:hover {
  border-color: rgba(59, 130, 246, 0.65);
}

.sep {
  height: 1px;
  background: var(--border);
  margin: 0.55rem 0;
}

.canvas {
  padding: 1.2rem 1rem 2rem;
}

.banner {
  margin: 0 0 0.75rem;
  color: var(--danger);
  font-size: 0.9rem;
}

.paper-wrap {
  display: flex;
  justify-content: center;
}

.paper {
  width: 860px;
  max-width: calc(100vw - 120px);
  min-height: 1050px;
  background: #fff;
  color: #111;
  border: 1px solid rgba(0, 0, 0, 0.08);
  box-shadow: 0 12px 50px rgba(0, 0, 0, 0.35);
  border-radius: 10px;
  padding: 22px 26px;
  outline: none;
  overflow: hidden;
  font-size: 14px;
  line-height: 1.55;
}

/* hidden file input */
.file {
  display: none;
}

/* Provide base styles for the default HTML template */
.paper :deep(.header) {
  text-align: center;
  padding-bottom: 10px;
  border-bottom: 2px solid #1f2937;
  margin-bottom: 14px;
}

.paper :deep(.name) {
  font-size: 30px;
  font-weight: 700;
  margin: 0;
}

.paper :deep(.tagline) {
  color: #374151;
  margin-top: 6px;
  padding: 10px 8px;
  border: 1px solid #d1d5db;
}

.paper :deep(.meta) {
  margin-top: 8px;
  color: #4b5563;
}

.paper :deep(.section) {
  margin-top: 14px;
}

.paper :deep(.section-title) {
  font-weight: 800;
  font-size: 16px;
  margin-bottom: 8px;
}

.paper :deep(.row) {
  display: flex;
  justify-content: space-between;
  gap: 10px;
  font-weight: 600;
}

.paper :deep(.p) {
  margin-top: 6px;
  color: #111827;
}

.paper :deep(ul) {
  margin: 6px 0 0 18px;
}

.paper :deep(li) {
  margin: 4px 0;
}

.paper :deep([data-hidden="1"]) {
  display: none !important;
}

.paper :deep(.img-block) {
  margin: 10px 0;
}

.paper :deep(.doc-img) {
  max-width: 100%;
  display: block;
  border-radius: 8px;
}

.paper :deep(.avatar-box) {
  width: 92px;
  height: 92px;
  border-radius: 12px;
  border: 1px dashed #cbd5e1;
  display: grid;
  place-items: center;
  color: #64748b;
  background: #f8fafc;
}

/* Modal */
.modal {
  position: fixed;
  inset: 0;
  background: rgba(0, 0, 0, 0.55);
  display: grid;
  place-items: center;
  padding: 1.5rem;
  z-index: 50;
}

.dialog {
  width: min(860px, 100%);
  background: #2b3546;
  border: 1px solid rgba(255, 255, 255, 0.08);
  border-radius: 14px;
  box-shadow: 0 24px 80px rgba(0, 0, 0, 0.45);
  position: relative;
}

.x {
  position: absolute;
  right: 12px;
  top: 10px;
  width: 36px;
  height: 36px;
  border-radius: 10px;
  border: 1px solid rgba(255, 255, 255, 0.12);
  background: rgba(0, 0, 0, 0.18);
  color: var(--text);
  cursor: pointer;
  font-size: 22px;
  line-height: 1;
}

.dialog-body {
  display: grid;
  grid-template-columns: 1fr 1px 1fr;
  gap: 0;
}

.col {
  padding: 18px 18px 16px;
}

.col h3 {
  margin: 0 0 12px;
  font-size: 15px;
  font-weight: 650;
}

.sepv {
  background: rgba(255, 255, 255, 0.08);
}

.list {
  display: flex;
  flex-direction: column;
  gap: 10px;
}

.row {
  display: flex;
  align-items: center;
  justify-content: space-between;
  gap: 12px;
  padding: 10px 10px;
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.08);
  background: rgba(0, 0, 0, 0.12);
}

.label {
  display: flex;
  align-items: center;
  gap: 10px;
  color: var(--text);
}

.badge {
  font-size: 12px;
  color: #cbd5e1;
  border: 1px solid rgba(59, 130, 246, 0.45);
  background: rgba(59, 130, 246, 0.14);
  padding: 2px 8px;
  border-radius: 999px;
}

.switch {
  position: relative;
  display: inline-block;
  width: 44px;
  height: 24px;
}

.switch input {
  opacity: 0;
  width: 0;
  height: 0;
}

.slider {
  position: absolute;
  cursor: pointer;
  inset: 0;
  background: rgba(255, 255, 255, 0.12);
  border: 1px solid rgba(255, 255, 255, 0.18);
  border-radius: 999px;
  transition: 0.2s;
}

.slider:before {
  position: absolute;
  content: "";
  height: 18px;
  width: 18px;
  left: 3px;
  top: 2px;
  background: #fff;
  border-radius: 50%;
  transition: 0.2s;
}

.switch input:checked + .slider {
  background: rgba(16, 185, 129, 0.85);
  border-color: rgba(16, 185, 129, 0.9);
}

.switch input:checked + .slider:before {
  transform: translateX(20px);
}

.switch input:disabled + .slider {
  opacity: 0.55;
  cursor: not-allowed;
}

.actions {
  display: grid;
  gap: 10px;
}

.bigbtn {
  width: 100%;
  padding: 12px 12px;
  border-radius: 12px;
  border: 1px solid rgba(255, 255, 255, 0.12);
  background: rgba(0, 0, 0, 0.12);
  color: var(--text);
  cursor: pointer;
  text-align: left;
}

.bigbtn:hover {
  border-color: rgba(59, 130, 246, 0.55);
}

.hint {
  margin: 12px 0 0;
  color: rgba(230, 237, 243, 0.75);
  font-size: 12px;
  line-height: 1.5;
}
</style>
