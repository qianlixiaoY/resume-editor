<script setup lang="ts">
import { ref } from "vue";
import { useRouter } from "vue-router";

import { useAuthStore } from "@/stores/auth";

const router = useRouter();
const auth = useAuthStore();

const username = ref("");
const password = ref("");
const mode = ref<"login" | "register">("login");

async function submit() {
  auth.error = null;
  try {
    if (mode.value === "login") {
      await auth.login(username.value.trim(), password.value);
    } else {
      await auth.register(username.value.trim(), password.value);
    }
    await router.push({ name: "editor" });
  } catch {
    /* error shown in store */
  }
}
</script>

<template>
  <div class="page">
    <div class="card">
      <h1>简历在线编辑</h1>
      <p class="sub">使用账号登录，或注册新账号（数据保存在服务端）。</p>

      <div class="tabs">
        <button type="button" :class="{ on: mode === 'login' }" @click="mode = 'login'">登录</button>
        <button type="button" :class="{ on: mode === 'register' }" @click="mode = 'register'">注册</button>
      </div>

      <form class="form" @submit.prevent="submit">
        <label>
          用户名
          <input v-model="username" type="text" autocomplete="username" required minlength="2" />
        </label>
        <label>
          密码
          <input v-model="password" type="password" autocomplete="current-password" required minlength="6" />
        </label>
        <p v-if="auth.error" class="err">{{ auth.error }}</p>
        <button class="primary" type="submit" :disabled="auth.loading">
          {{ mode === "login" ? "登录" : "注册并登录" }}
        </button>
      </form>
    </div>
  </div>
</template>

<style scoped>
.page {
  min-height: 100vh;
  display: flex;
  align-items: center;
  justify-content: center;
  padding: 1.5rem;
}

.card {
  width: 100%;
  max-width: 400px;
  background: var(--surface);
  border: 1px solid var(--border);
  border-radius: var(--radius);
  padding: 1.75rem 1.5rem;
  box-shadow: 0 12px 40px rgba(0, 0, 0, 0.35);
}

h1 {
  margin: 0 0 0.5rem;
  font-size: 1.35rem;
  font-weight: 600;
}

.sub {
  margin: 0 0 1.25rem;
  color: var(--muted);
  font-size: 0.9rem;
  line-height: 1.5;
}

.tabs {
  display: flex;
  gap: 0.5rem;
  margin-bottom: 1rem;
}

.tabs button {
  flex: 1;
  padding: 0.5rem;
  border-radius: 6px;
  border: 1px solid var(--border);
  background: transparent;
  color: var(--muted);
  cursor: pointer;
}

.tabs button.on {
  background: rgba(59, 130, 246, 0.15);
  color: var(--text);
  border-color: var(--accent);
}

.form {
  display: flex;
  flex-direction: column;
  gap: 0.9rem;
}

label {
  display: flex;
  flex-direction: column;
  gap: 0.35rem;
  font-size: 0.85rem;
  color: var(--muted);
}

input {
  padding: 0.55rem 0.65rem;
  border: 1px solid var(--border);
  border-radius: 6px;
  background: var(--bg);
  color: var(--text);
}

input:focus {
  outline: 2px solid rgba(59, 130, 246, 0.45);
  outline-offset: 0;
}

.err {
  margin: 0;
  color: var(--danger);
  font-size: 0.88rem;
}

.primary {
  margin-top: 0.25rem;
  padding: 0.65rem 1rem;
  border: none;
  border-radius: 6px;
  background: var(--accent);
  color: #fff;
  font-weight: 600;
  cursor: pointer;
}

.primary:disabled {
  opacity: 0.6;
  cursor: not-allowed;
}

.primary:hover:not(:disabled) {
  background: var(--accent-hover);
}
</style>
