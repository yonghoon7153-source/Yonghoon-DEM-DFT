import { defineConfig } from "vite";
import react from "@vitejs/plugin-react";
import basicSsl from "@vitejs/plugin-basic-ssl";

// 폰에서 카메라·마이크를 쓰려면 HTTPS 가 필요하다: npm run dev:https (자체 서명 인증서)
export default defineConfig(({ mode }) => ({
  base: "./",
  // 구형 모바일의 모듈 로더도 앱을 열 수 있도록 최신 문법과 CSS를 변환한다.
  build: { target: ["es2019", "safari12", "ios12", "chrome70"] },
  plugins: [react(), ...(mode === "https" ? [basicSsl()] : [])],
  server: {
    proxy: { "/api": { target: process.env.BRIDGE_URL ?? "http://127.0.0.1:8787", changeOrigin: false } },
  },
  optimizeDeps: { exclude: ["@mediapipe/tasks-vision"] },
}));
