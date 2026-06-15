import { defineStore } from "pinia";
import { ref, computed } from "vue";
import type { Router } from "vue-router";

import client, { getStoredToken, setStoredToken } from "@/api/client";

export const useAuthStore = defineStore("auth", () => {
  const token = ref<string | null>(getStoredToken());
  const username = ref<string | null>(null);
  const loading = ref(false);
  const error = ref<string | null>(null);

  const isAuthenticated = computed(() => Boolean(token.value));

  function setToken(t: string | null) {
    token.value = t;
    setStoredToken(t);
  }

  function clear() {
    setToken(null);
    username.value = null;
  }

  async function fetchMe() {
    if (!token.value) return;
    username.value = 'test';
    // const { data } = await client.get<{ id: number; username: string }>("/api/auth/me");
    // username.value = data.username;
  }

  async function login(u: string, p: string) {
    loading.value = true;
    error.value = null;
    try {
      const { data } = await client.post<{ access_token: string; token_type: string }>("/api/auth/login", {
        username: u,
        password: p,
      });
      setToken(data.access_token);
      await fetchMe();
    } catch (e: unknown) {
      error.value = getErr(e) || "登录失败";
      throw e;
    } finally {
      loading.value = false;
    }
  }

  async function register(u: string, p: string) {
    loading.value = true;
    error.value = null;
    try {
      const { data } = await client.post<{ access_token: string; token_type: string }>("/api/auth/register", {
        username: u,
        password: p,
      });
      setToken(data.access_token);
      await fetchMe();
    } catch (e: unknown) {
      error.value = getErr(e) || "注册失败";
      throw e;
    } finally {
      loading.value = false;
    }
  }

  function logout(router: Router) {
    clear();
    router.push({ name: "login" });
  }

  return { token, username, loading, error, isAuthenticated, login, register, fetchMe, logout, setToken, clear };
});

function getErr(e: unknown): string {
  if (e && typeof e === "object" && "response" in e) {
    const d = (e as { response?: { data?: { detail?: string | string[] } } }).response?.data;
    const det = d?.detail;
    if (Array.isArray(det)) {
      return det
        .map((x) => (typeof x === "object" && x && "msg" in x ? String((x as { msg: string }).msg) : String(x)))
        .join("; ");
    }
    if (typeof det === "string") return det;
  }
  return "";
}
