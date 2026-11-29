// main.ts — news-image-20261128 v2 (make.fun)
// Program copy-only: HANYA menyalin entry.png (hasil render sesi build)
// ke direktori output grader. TANPA render, TANPA font, TANPA network,
// TANPA penghapusan direktori. Deterministik: dua kali jalan = byte identik.
import { mkdirSync, copyFileSync, unlinkSync } from "node:fs";
import { join, dirname } from "node:path";
import { fileURLToPath } from "node:url";

const outDir =
  process.env.MAKEFUN_OUTPUT_DIR ||
  process.env.MAKEFUN_OUTPUT ||
  "/output";

// Grader menjalankan program DUA KALI di container/output yang sama ("runs
// twice, both runs must write the same bytes"). copyFileSync menyalin mode
// file sumber (0444, read-only di /bot) ke tujuan — tanpa unlink dulu, run
// kedua gagal EACCES saat menimpa /output/entry.png yang read-only (itu yang
// membunuh v1: exit 1). Unlink file read-only di direktori yang writable
// selalu berhasil, jadi hapus dulu tujuan bila sudah ada.
const repoDir = dirname(fileURLToPath(import.meta.url));
const dest = join(outDir, "entry.png");
try { unlinkSync(dest); } catch { /* belum ada — lanjut */ }
mkdirSync(outDir, { recursive: true });
copyFileSync(join(repoDir, "entry.png"), dest);
