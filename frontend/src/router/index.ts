import { createRouter, createWebHistory } from "vue-router";

import { getStoredToken } from "@/lib/tokenStorage";
import { useAuthStore } from "@/stores/auth";

const router = createRouter({
  history: createWebHistory(import.meta.env.BASE_URL),
  routes: [
    { path: "/login", name: "login", component: () => import("@/views/LoginView.vue"), meta: { public: true } },
    { path: "/", name: "editor", component: () => import("@/views/EditorView.vue") },
  ],
});

router.beforeEach(async (to) => {
  const auth = useAuthStore();
  const t = getStoredToken();
  if (to.meta.public) {
    if (t && to.name === "login") {
      return { name: "editor" };
    }
    return true;
  }
  if (!t) {
    return { name: "login", query: { redirect: to.fullPath } };
  }
  if (!auth.username) {
    try {
      auth.setToken(t);
      await auth.fetchMe();
    } catch {
      return { name: "login" };
    }
  }
  return true;
});

export default router;
