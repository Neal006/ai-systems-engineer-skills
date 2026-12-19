#!/usr/bin/env node

/**
 * sync-content.mjs
 *
 * Pre-build script. Copies Markdown from the repo root into Starlight pages under
 * site/src/content/docs/, adds front matter, and rewrites relative links so they
 * point at site pages or at the file on GitHub. Run with `npm run sync`.
 * The generated folders are git-ignored; only index.mdx is hand-written.
 */

import fs from 'node:fs';
import path from 'node:path';

const REPO = path.resolve(import.meta.dirname, '..', '..');
const OUT = path.resolve(import.meta.dirname, '..', 'src', 'content', 'docs');
const BASE = '/ai-systems-engineer-skills';
const GITHUB_BLOB = 'https://github.com/Neal006/ai-systems-engineer-skills/blob/main';

/** Pages copied from the repo. `src` is relative to the repo root. */
const DOCS = [
  ['QUICKSTART.md', 'docs/getting-started', 'Getting Started', 'Installation and first steps'],
  ['SKILLS_GUIDE.md', 'docs/skills-guide', 'Skills Guide', 'How to choose a skill, and how skills combine'],
  ['docs/INTAKE.md', 'docs/intake', 'Intake', 'Adopt an existing AI system'],
  ['docs/local_skill_development.md', 'docs/local-development', 'Local Development', 'Develop and test the plugin locally'],
  ['docs/WORKFLOW_COMMANDS.md', 'workflow/overview', 'Workflow Commands', 'The 9 commands and the 8 phases'],
  ['docs/DESIGN.md', 'project/design', 'Design', 'Why the plugin is built this way'],
  ['CONTRIBUTING.md', 'project/contributing', 'Contributing', 'How to add or improve a skill'],
  ['CHANGELOG.md', 'project/changelog', 'Changelog', 'Version history'],
  ['ROADMAP.md', 'project/roadmap', 'Roadmap', 'What comes next'],
  ['PRIVACY.md', 'project/privacy', 'Privacy', 'What the plugin reads, writes and sends'],
];

const routeBySource = new Map(DOCS.map(([src, dest]) => [src, dest]));

function readdirs(dir) {
  return fs.existsSync(dir) ? fs.readdirSync(dir, { withFileTypes: true }) : [];
}

// Workflow pages and skill pages are discovered from the tree
for (const f of readdirs(path.join(REPO, 'docs', 'workflow'))) {
  if (f.isFile() && f.name.endsWith('.md')) {
    const slug = f.name.replace(/\.md$/, '');
    routeBySource.set(`docs/workflow/${f.name}`, `workflow/${slug}`);
  }
}
const SKILL_DIRS = readdirs(path.join(REPO, 'plugin', 'skills')).filter((d) => d.isDirectory());
for (const d of SKILL_DIRS) {
  routeBySource.set(`plugin/skills/${d.name}/SKILL.md`, `skills/${d.name}`);
}

function escapeYaml(text) {
  return JSON.stringify(text);
}

function rewriteLinks(body, srcRel) {
  const srcDir = path.posix.dirname(srcRel);
  return body.replace(/\]\(([^)\s]+)\)/g, (whole, url) => {
    if (/^(https?:|mailto:|#)/.test(url)) return whole;
    const [target, hash] = url.split('#');
    if (!target) return whole;
    const resolved = path.posix.normalize(path.posix.join(srcDir, target));
    const route = routeBySource.get(resolved);
    if (route) return `](${BASE}/${route}/${hash ? '#' + hash : ''})`;
    return `](${GITHUB_BLOB}/${resolved}${hash ? '#' + hash : ''})`;
  });
}

function stripFrontMatter(text) {
  if (!text.startsWith('---\n')) return { meta: {}, body: text };
  const end = text.indexOf('\n---', 4);
  if (end === -1) return { meta: {}, body: text };
  const meta = {};
  for (const line of text.slice(4, end).split('\n')) {
    const m = line.match(/^([A-Za-z_-]+):\s*(.*)$/);
    if (m) meta[m[1]] = m[2].replace(/^["']|["']$/g, '');
  }
  return { meta, body: text.slice(end + 4).replace(/^\n/, '') };
}

function dropFirstHeading(body) {
  return body.trimStart().replace(/^#\s+.*\n+/, '');
}

function firstHeading(body, fallback) {
  const m = body.match(/^#\s+(.*)$/m);
  return m ? m[1].trim() : fallback;
}

function write(dest, title, description, body) {
  const file = path.join(OUT, `${dest}.md`);
  fs.mkdirSync(path.dirname(file), { recursive: true });
  const front = `---\ntitle: ${escapeYaml(title)}\ndescription: ${escapeYaml(description)}\n---\n\n`;
  fs.writeFileSync(file, front + body);
}

// Remove old generated output so deleted pages do not linger
for (const dir of ['docs', 'workflow', 'skills', 'project']) {
  fs.rmSync(path.join(OUT, dir), { recursive: true, force: true });
}

let count = 0;

for (const [src, dest, title, description] of DOCS) {
  const file = path.join(REPO, src);
  if (!fs.existsSync(file)) {
    console.warn(`skip (missing): ${src}`);
    continue;
  }
  const { body } = stripFrontMatter(fs.readFileSync(file, 'utf8'));
  write(dest, title, description, rewriteLinks(dropFirstHeading(body), src));
  count++;
}

for (const f of readdirs(path.join(REPO, 'docs', 'workflow'))) {
  if (!f.isFile() || !f.name.endsWith('.md')) continue;
  const src = `docs/workflow/${f.name}`;
  const text = fs.readFileSync(path.join(REPO, src), 'utf8');
  const heading = (text.match(/^#\s+(.*)$/m) || [null, f.name.replace(/\.md$/, '')])[1];
  const { body } = stripFrontMatter(text);
  write(`workflow/${f.name.replace(/\.md$/, '')}`, heading, `Workflow page: ${heading}`, rewriteLinks(dropFirstHeading(body), src));
  count++;
}

for (const d of SKILL_DIRS) {
  const src = `plugin/skills/${d.name}/SKILL.md`;
  const { meta, body } = stripFrontMatter(fs.readFileSync(path.join(REPO, src), 'utf8'));
  const title = firstHeading(body, d.name);
  const description = (meta.description || `${d.name} skill`).slice(0, 300);
  const intro = `> Install: \`/plugin install ai-systems-engineer@ai-systems-skills\`\n\n`;
  write(`skills/${d.name}`, title, description, intro + rewriteLinks(dropFirstHeading(body), src));
  count++;
}

console.log(`synced ${count} pages`);
