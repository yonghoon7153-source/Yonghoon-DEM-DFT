import { readFile, rename, writeFile } from "node:fs/promises";
import { join } from "node:path";
import { defineConfig, type Plugin } from "vite";
import react from "@vitejs/plugin-react";
import basicSsl from "@vitejs/plugin-basic-ssl";

// Pages는 없는 JS 경로에도 SPA HTML을 반환할 수 있다. 이번 빌드에 실제로
// 들어간 해시 파일에만 장기 캐시를 붙이고, 이전 배포의 파일명은 재사용하지 않는다.
function pagesAssetHeaders(): Plugin {
  return {
    name: "pages-asset-headers",
    apply: "build",
    async writeBundle({ dir }, bundle) {
      if (!dir) return;
      const base = await readFile(new URL("./public/_headers", import.meta.url), "utf8");
      const rules = Object.keys(bundle)
        .filter((name) => /^assets\/[\w.-]+-[\w-]{8,}\.\w+$/.test(name))
        // Pages allows 100 rules including the global and two draft rules.
        // Omitted assets retain the platform default cache policy.
        .sort((a,b)=>Number(/\.(js|css)$/.test(b))-Number(/\.(js|css)$/.test(a)) || a.localeCompare(b,"en"))
        .slice(0,Math.max(0,100-base.split("\n").filter(line=>line.startsWith("/")).length))
        .map((name) => `/${name}\n  Cache-Control: public, max-age=31536000, immutable\n`);
      // 로컬 Pages가 쓰는 도중의 빈 파일을 읽지 않도록 완성된 파일을 교체한다.
      const pending = join(dir, "_headers.tmp");
      await writeFile(pending, [base, ...rules].join("\n"));
      await rename(pending, join(dir, "_headers"));
    },
  };
}

// 폰에서 카메라·마이크를 쓰려면 HTTPS 가 필요하다: npm run dev:https (자체 서명 인증서)
export default defineConfig(({ mode }) => ({
  base: "./",
  // 구형 모바일의 모듈 로더도 앱을 열 수 있도록 최신 문법과 CSS를 변환한다.
  build: {
    target: ["es2019", "safari12", "ios12", "chrome70"],
    // 전환 중 HTML로 캐시된 종전 8자리 진입 파일과 경로를 분리한다.
    rollupOptions: mode === "pages" ? { output: { entryFileNames: "assets/[name]-[hash:12].js" } } : {},
  },
  plugins: [react(), ...(mode === "https" ? [basicSsl()] : []), ...(mode === "pages" ? [pagesAssetHeaders()] : [])],
  server: {
    proxy: { "/api": { target: process.env.BRIDGE_URL ?? "http://127.0.0.1:8787", changeOrigin: false } },
  },
  optimizeDeps: { exclude: ["@mediapipe/tasks-vision"] },
}));
