import { defineConfig, globalIgnores } from "eslint/config";
import nextVitals from "eslint-config-next/core-web-vitals";
import nextTs from "eslint-config-next/typescript";

const eslintConfig = defineConfig([
  ...nextVitals,
  ...nextTs,
  // Override default ignores of eslint-config-next.
  globalIgnores([
    // Default ignores of eslint-config-next:
    ".next/**",
    "out/**",
    "build/**",
    "next-env.d.ts",
    // Dépôts ERP séparés (frappe_docker, forex_drilling), pas du code du site.
    "ERP/**",
    // Builds compilés (Studio Sanity, worktrees Claude) : ils saturent la mémoire d'ESLint.
    "dist/**",
    ".claude/**",
    // Films three.js rendus hors du site (video/), pas du code Next.
    "video/**",
  ]),
]);

export default eslintConfig;
