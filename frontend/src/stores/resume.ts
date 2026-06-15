import { defineStore } from "pinia";
import { ref } from "vue";

import client from "@/api/client";

export const useResumeStore = defineStore("resume", () => {
  const html = ref<string>("");
  const loading = ref(false);
  const saving = ref(false);
  const error = ref<string | null>(null);

  async function load() {
    loading.value = true;
    error.value = null;
    try {
      const { data: res } = await client.get<{ html: string }>("/api/resume");
      html.value = res.html;
    } catch (e: unknown) {
      error.value = "加载失败";
      throw e;
    } finally {
      loading.value = false;
    }
  }

  async function save(nextHtml?: string) {
    if (typeof nextHtml === "string") html.value = nextHtml;
    if (!html.value) return;
    saving.value = true;
    error.value = null;
    try {
      const { data: res } = await client.put<{ html: string }>("/api/resume", { html: html.value });
      html.value = res.html;
    } catch (e: unknown) {
      error.value = "保存失败";
      throw e;
    } finally {
      saving.value = false;
    }
  }

  return { html, loading, saving, error, load, save };
});
