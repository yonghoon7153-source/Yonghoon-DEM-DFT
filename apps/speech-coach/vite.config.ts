import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import basicSsl from "@vitejs/plugin-basic-ssl";

// 폰에서 카메라·마이크를 쓰려면 HTTPS 가 필요하다: npm run dev:https (자체 서명 인증서)
export default defineConfig(({ mode }) => ({
  base: "./",
  plugins: [react(), ...(mode === "https" ? [basicSsl()] : [])],
  server: {
    proxy: { "/api": { target: process.env.BRIDGE_URL ?? "http://127.0.0.1:8787", changeOrigin: true } },
  },
  optimizeDeps: { exclude: ["@mediapipe/tasks-vision"] },
}));
