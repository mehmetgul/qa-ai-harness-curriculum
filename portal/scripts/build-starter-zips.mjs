// Bundles each project in ../starter-code and ../reference-solutions into a .zip served
// from public/downloads/, plus a manifest.json the portal reads to render download buttons.
//
// Output:
//   public/downloads/<folder>-starter.zip
//   public/downloads/<folder>-reference.zip
//   public/downloads/manifest.json   { phases: {num: {...}}, addons: {key: {...}} }
//
// Run: node scripts/build-starter-zips.mjs   (wired into predev/prebuild)
import { readFileSync, writeFileSync, mkdirSync, readdirSync, rmSync, existsSync, statSync } from 'node:fs';
import { fileURLToPath } from 'node:url';
import { dirname, join, resolve, relative } from 'node:path';
import JSZip from 'jszip';

const __dirname = dirname(fileURLToPath(import.meta.url));
const REPO_ROOT = resolve(__dirname, '..', '..');
const OUT_DIR = resolve(__dirname, '..', 'public', 'downloads');

// Never bundle build/venv/cache noise even if it slips into a tree.
const SKIP_DIRS = new Set(['.venv', '__pycache__', '.pytest_cache', '.git', 'node_modules', '.mypy_cache']);
const SKIP_FILES = new Set(['.DS_Store']);

// addon folder -> the key used in the portal's Addons page
const ADDON_KEY = {
  'addon-rag-eval': 'rag',
  'addon-redteam': 'redteam',
  'addon-multimodal': 'multimodal',
  'addon-prod-eval-ci': 'prod',
  'addon-browser-agent': 'browser',
};

function walk(dir, base, files = []) {
  for (const ent of readdirSync(dir, { withFileTypes: true })) {
    if (ent.isDirectory()) {
      if (SKIP_DIRS.has(ent.name)) continue;
      walk(join(dir, ent.name), base, files);
    } else if (ent.isFile() && !SKIP_FILES.has(ent.name)) {
      files.push(relative(base, join(dir, ent.name)));
    }
  }
  return files;
}

async function zipFolder(absFolder, topName) {
  const zip = new JSZip();
  const root = zip.folder(topName);
  const rels = walk(absFolder, absFolder);
  for (const rel of rels) {
    root.file(rel.split('\\').join('/'), readFileSync(join(absFolder, rel)));
  }
  return {
    buffer: await zip.generateAsync({ type: 'nodebuffer', compression: 'DEFLATE' }),
    fileCount: rels.length,
  };
}

function listProjects(treeRel) {
  const treeAbs = resolve(REPO_ROOT, treeRel);
  if (!existsSync(treeAbs)) return [];
  return readdirSync(treeAbs, { withFileTypes: true })
    .filter((e) => e.isDirectory())
    .map((e) => e.name)
    .sort();
}

async function main() {
  rmSync(OUT_DIR, { recursive: true, force: true });
  mkdirSync(OUT_DIR, { recursive: true });

  const manifest = { generatedFrom: 'starter-code + reference-solutions', phases: {}, addons: {} };

  // union of folder names across both trees (they mirror each other)
  const folders = Array.from(new Set([...listProjects('starter-code'), ...listProjects('reference-solutions')])).sort();

  for (const folder of folders) {
    const entry = { folder };
    for (const [tree, kind] of [['starter-code', 'starter'], ['reference-solutions', 'reference']]) {
      const abs = resolve(REPO_ROOT, tree, folder);
      if (!existsSync(abs) || !statSync(abs).isDirectory()) continue;
      const top = kind === 'reference' ? `${folder}-reference` : folder;
      const { buffer, fileCount } = await zipFolder(abs, top);
      const file = `${folder}-${kind}.zip`;
      writeFileSync(join(OUT_DIR, file), buffer);
      entry[kind] = { file, kb: Math.max(1, Math.round(buffer.length / 1024)), files: fileCount };
    }

    const pm = /^phase-(\d\d)-/.exec(folder);
    if (pm) {
      manifest.phases[String(Number(pm[1]))] = entry;
    } else if (ADDON_KEY[folder]) {
      manifest.addons[ADDON_KEY[folder]] = entry;
    }
  }

  writeFileSync(join(OUT_DIR, 'manifest.json'), JSON.stringify(manifest, null, 2));

  const nP = Object.keys(manifest.phases).length;
  const nA = Object.keys(manifest.addons).length;
  const zips = readdirSync(OUT_DIR).filter((f) => f.endsWith('.zip')).length;
  console.log(`[starter-zips] ${zips} zips for ${nP} phases + ${nA} add-ons -> public/downloads/`);
}

main().catch((e) => {
  console.error('[starter-zips] FAILED:', e);
  process.exit(1);
});
