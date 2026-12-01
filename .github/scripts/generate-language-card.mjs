import { mkdir, readFile, writeFile } from "node:fs/promises";

const owner = process.env.GITHUB_REPOSITORY_OWNER || "J1angJJ";
const token = process.env.GITHUB_TOKEN;
const headers = {
  Accept: "application/vnd.github+json",
  "X-GitHub-Api-Version": "2022-11-28",
  "User-Agent": "profile-language-card",
};

if (token) {
  headers.Authorization = `Bearer ${token}`;
}

async function request(url) {
  const response = await fetch(url, { headers });
  if (!response.ok) {
    throw new Error(`${response.status} ${response.statusText}: ${url}`);
  }
  return response.json();
}

function escapeXml(value) {
  return String(value)
    .replaceAll("&", "&amp;")
    .replaceAll("<", "&lt;")
    .replaceAll(">", "&gt;")
    .replaceAll('"', "&quot;");
}

async function listRepos() {
  const repos = [];
  for (let page = 1; page <= 10; page += 1) {
    const batch = await request(
      `https://api.github.com/users/${owner}/repos?type=owner&sort=updated&per_page=100&page=${page}`,
    );
    repos.push(
      ...batch.filter((repo) => !repo.fork && !repo.archived && repo.name !== owner),
    );
    if (batch.length < 100) break;
  }
  return repos;
}

async function collectLanguages(repos) {
  const totals = new Map();
  for (const repo of repos) {
    const languages = await request(repo.languages_url);
    for (const [language, bytes] of Object.entries(languages)) {
      totals.set(language, (totals.get(language) || 0) + bytes);
    }
  }
  return [...totals.entries()]
    .filter(([, bytes]) => bytes > 0)
    .sort((a, b) => b[1] - a[1]);
}

const palette = ['#adefd3', '#80bfce', '#b6a8e3', '#d0dcd9', '#72959d', '#b8ad95'];

function buildSvg(languages, snapshot, mobile = false, light = false) {
  const colors = light
    ? { bg: '#f5f8f7', fg: '#1a3036', text: '#314f54', muted: '#4f696e', accent: '#136b67', series: ['#287f75', '#3f7e98', '#8270b1', '#8ca5a0', '#4b6970', '#a5977d'] }
    : { bg: '#071015', fg: '#e7f4f1', text: '#dfebe7', muted: '#91aaa9', accent: '#adefd3', series: palette };
  const total = languages.reduce((n, [, bytes]) => n + bytes, 0);
  const top = languages.slice(0, 5);
  const other = total - top.reduce((n, [, bytes]) => n + bytes, 0);
  if (other > 0) top.push(['Other', other]);
  const width = mobile ? 620 : 1120;
  const height = mobile ? 480 : 302;
  const margin = mobile ? 36 : 52;
  const barWidth = width - margin * 2;
  let offset = 0;
  const marks = top.map(([name, bytes], i) => {
    const pct = total ? bytes / total : 0;
    const x = margin + offset * barWidth;
    offset += pct;
    const col = colors.series[i];
    const column = mobile ? i % 2 : i % 3;
    const row = mobile ? Math.floor(i / 2) : Math.floor(i / 3);
    const lx = margin + column * (barWidth / (mobile ? 2 : 3));
    const ly = (mobile ? 259 : 191) + row * (mobile ? 57 : 43);
    return `<rect x="${x.toFixed(2)}" y="${mobile ? 185 : 127}" width="${Math.max(0, pct * barWidth - 3).toFixed(2)}" height="${mobile ? 25 : 24}" rx="3" fill="${col}"/>
    <circle cx="${lx+4}" cy="${ly-5}" r="4" fill="${col}"/>
    <text x="${lx+20}" y="${ly}" fill="${colors.text}" font-size="${mobile ? 21 : 18}">${escapeXml(name)}</text>
    <text x="${lx+(mobile ? 224 : 275)}" y="${ly}" text-anchor="end" fill="${colors.muted}" font-size="${mobile ? 20 : 17}">${(pct*100).toFixed(1)}%</text>`;
  }).join('');
  const date = snapshot.slice(0, 10).replaceAll('-', '.');
  return `<svg xmlns="http://www.w3.org/2000/svg" width="${width}" height="${height}" viewBox="0 0 ${width} ${height}" role="img" aria-labelledby="title desc">
  <title id="title">Code composition</title><desc id="desc">Language distribution by bytes in public non-fork, non-archived repositories. Snapshot ${date}.</desc>
  <rect width="${width}" height="${height}" fill="${colors.bg}"/>
  <g font-family="Arial, Helvetica, sans-serif">
    <text x="${margin}" y="${mobile ? 46 : 39}" font-family="monospace" font-size="${mobile ? 17 : 14}" letter-spacing="2" fill="${colors.accent}">CODE / COMPOSITION</text>
    <text x="${margin}" y="${mobile ? 100 : 87}" font-size="${mobile ? 34 : 32}" fill="${colors.fg}">A little of what I build with.</text>
    <text x="${mobile ? margin : width-margin}" y="${mobile ? 139 : 83}" text-anchor="${mobile ? 'start' : 'end'}" font-size="${mobile ? 17 : 14}" fill="${colors.muted}">PUBLIC SOURCE REPOS · BYTES</text>
    ${marks}
    <text x="${margin}" y="${height-27}" font-family="monospace" font-size="${mobile ? 15 : 12}" fill="${colors.muted}">SNAPSHOT / ${date}</text>
  </g>
</svg>\n`;
}

// A captured snapshot enables faithful local previews without network credentials.
const inputIndex = process.argv.indexOf('--input');
let snapshot;
if (inputIndex >= 0) {
  snapshot = JSON.parse(await readFile(process.argv[inputIndex + 1], 'utf8'));
} else {
  const repos = await listRepos();
  snapshot = { date: new Date().toISOString(), languages: await collectLanguages(repos) };
}
if (!Array.isArray(snapshot.languages) || !snapshot.languages.length ||
    snapshot.languages.some(([name, bytes]) => typeof name !== 'string' || !Number.isFinite(bytes) || bytes < 0)) {
  throw new Error('Expected non-empty language byte totals.');
}
await mkdir('readme/resources', { recursive: true });
await writeFile('readme/resources/code-composition.svg', buildSvg(snapshot.languages, snapshot.date));
await writeFile('readme/resources/code-composition-mobile.svg', buildSvg(snapshot.languages, snapshot.date, true));
await writeFile('readme/resources/code-composition-light.svg', buildSvg(snapshot.languages, snapshot.date, false, true));
await writeFile('readme/resources/code-composition-mobile-light.svg', buildSvg(snapshot.languages, snapshot.date, true, true));
