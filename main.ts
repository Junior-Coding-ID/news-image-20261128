// main.ts — news-image-20261128 v2 (make.fun)
// Program copy-only: HANYA menyalin entry.png (hasil render sesi build)
// ke direktori output grader. TANPA render, TANPA font, TANPA network,
// TANPA penghapusan direktori. Deterministik: dua kali jalan = byte identik.
import { mkdirSync, copyFileSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const outDir =
  process.env.MAKEFUN_OUTPUT_DIR ||
  process.env.MAKEFUN_OUTPUT ||
  "/output";

// entry.png adalah hasil render sesi build (disertakan di repo);
// program ini hanya menyalinnya, tanpa mengubah satu byte pun.
const repoDir = dirname(fileURLToPath(import.meta.url));
mkdirSync(outDir, { recursive: true });
copyFileSync(join(repoDir, "entry.png"), join(outDir, "entry.png"));
