import axios from "axios";

import { getStoredToken, setStoredToken, TOKEN_KEY } from "@/lib/tokenStorage";

const client = axios.create({
  baseURL: "/",
  timeout: 15000,
  headers: { "Content-Type": "application/json" },
});

client.interceptors.request.use((config) => {
  const t = getStoredToken();
  if (t) {
    config.headers.Authorization = `Bearer ${t}`;
  }
  return config;
});

client.interceptors.response.use(
  (r) => r,
  (err) => {
    const path = err?.config?.url ?? "";
    const isAuthForm = path.includes("/api/auth/login") || path.includes("/api/auth/register");
    if (err?.response?.status === 401 && !isAuthForm) {
      setStoredToken(null);
      if (!window.location.pathname.includes("/login")) {
        window.location.assign("/login");
      }
    }
    return Promise.reject(err);
  }
);

export { TOKEN_KEY, client as default, setStoredToken, getStoredToken };
