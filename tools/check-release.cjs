'use strict';

const assert = require('node:assert/strict');
const { createHash } = require('node:crypto');
const fs = require('node:fs');
const path = require('node:path');
const { spawnSync } = require('node:child_process');

const packaged = process.argv.includes('--packaged');
const root = path.resolve(__dirname, '..', packaged ? '.work/release/app' : '.');
const project = require('node:module').createRequire(path.join(root, 'index.js'));
const hidden = new Set(['.git', '.work', '.qa', '.cache', '.pnpm-store', 'node_modules',
  '__pycache__', '.reference', '.ssh', '.aws', '.agents', '.codex']);
const privateFiles = /(?:^|\/)patterns\/references\/|^output\/nocturne\/(?:reference-review\.html|[^/]*comparison[^/]*\.png|Surface-lighting\.png)$|(?:^|\/)(?:\.env(?:\.(?!example$)[^/]*)?|\.DS_Store|Thumbs\.db)$|\.(?:py[co]|log|blend\d?|zip|glb|pdf|pem|pfx|p12|key)$/i;
const machinePath = /(?:\b[a-z]:[\\/](?:Users|Documents and Settings|Temp|Workspace)[\\/][\w.-]+|\bfile:\/\/{2,}(?:[a-z]:[\\/]|(?:home|Users|mnt|tmp)\/)[\w.-]+|(?:^|[^\w:/])\/(?:home|Users|mnt\/[a-z]|private\/var\/folders)\/[\w.-]+)/im;
const errors = [];

// Hash the verified upstream notices with LF line endings, including copyright and all OFL terms.
const plexNotice = '37784b44044a4ffd9256702b7c0982c37e5c8887ba90c6dca0479aea93dc898d';
const cinzelNotice = 'f2b3029aba64c378bf0963b62945eee15e564fe4330b934c8f2eb058282b5e83';
const fontNotices = [
  [/^eb-garamond-.+\.woff2$/, 'eb-garamond.LICENSE.txt',
    '0985066662eb755ed3683ae5482a81a9195b49ce3f7e165cc2388b3dbece7dd7'],
  [/^ibm-plex-mono-.+\.woff2$/, 'ibm-plex-mono.LICENSE.txt', plexNotice],
  [/^ibm-plex-sans-.+\.woff2$/, 'ibm-plex-sans.LICENSE.txt', plexNotice],
  [/^Cinzel\.ttf$/, 'OFL-Cinzel.txt', cinzelNotice]
];

function checkFontNotice(file, files, notice, expected) {
  const absolute = path.join(root, notice);
  if (!files.has(notice) || !fs.lstatSync(absolute, { throwIfNoEntry: false })?.isFile()) {
    errors.push(`${file}: missing font notice ${notice}`);
    return;
  }
  const content = fs.readFileSync(absolute, 'utf8').replace(/\r\n/g, '\n');
  if (createHash('sha256').update(content).digest('hex') !== expected) {
    errors.push(`${notice}: expected the complete upstream copyright and OFL notice`);
  }
}

function excluded(file) {
  return file.split('/').some(part => hidden.has(part)) || privateFiles.test(file);
}

function walk(directory = '') {
  const entries = fs.readdirSync(path.join(root, directory), { withFileTypes: true });
  const files = [];
  for (const entry of entries) {
    const file = path.posix.join(directory, entry.name);
    if (excluded(file)) continue;
    if (entry.isDirectory()) files.push(...walk(file));
    else files.push(file);
  }
  return files;
}

function releaseFiles() {
  if (packaged) return walk();
  // Check new local files before staging. Release builds explicitly check the Git index.
  const flags = process.argv.includes('--index') ? [] : ['--others', '--exclude-standard'];
  const git = spawnSync('git', ['ls-files', '-z', '--stage', ...flags], { cwd: root, encoding: 'utf8' });
  if (git.status !== 0 || !git.stdout || !fs.existsSync(path.join(root, '.git'))) return walk();
  return git.stdout.split('\0').filter(Boolean).map(entry => {
    const tab = entry.indexOf('\t');
    const file = entry.slice(tab + 1);
    if (/^(?:120000|160000) /.test(entry)) errors.push(`Unexpected Git link: ${file}`);
    return file;
  });
}

function* links(ext, content) {
  if (ext === '.md') {
    const markdown = content.replace(/^ {0,3}(`{3,}|~{3,}).*\r?\n[\s\S]*?^ {0,3}\1[\t ]*\r?$/gm, '');
    for (const match of markdown.matchAll(/\]\(\s*(?:<([^>]+)>|((?:[^()\s]|\([^()]*\))+))|^ {0,3}\[[^\]\n]+\]:\s*(?:<([^>]+)>|(\S+))/gm)) {
      yield match.slice(1).find(Boolean);
    }
    content = markdown;
  }
  if (ext === '.html' || ext === '.md') {
    for (const tag of content.match(/<[a-z][^<>]*>/gi) || []) {
      for (const match of tag.matchAll(/\s(?:href|src|poster)\s*=\s*(?:"([^"]*)"|'([^']*)'|([^\s>]+))/gi)) {
        yield match.slice(1).find(value => value !== undefined);
      }
    }
  }
  if (ext === '.css' || ext === '.html') {
    for (const match of content.matchAll(/url\(\s*(?:"([^"]*)"|'([^']*)'|([^)'"]*))\s*\)|@import\s+["']([^"']+)["']/gi)) {
      yield match.slice(1).find(value => value !== undefined);
    }
  }
}

function checkLink(file, url, files, directories) {
  const target = url.trim().split(/[?#]/, 1)[0].replace(/&amp;/g, '&');
  if (!target || target.startsWith('//') || /^[a-z][\w+.-]*:/i.test(target)) return;
  let destination;
  try {
    const decoded = decodeURIComponent(target).replace(/\\/g, '/');
    destination = decoded.startsWith('/')
      ? path.posix.normalize(decoded.slice(1))
      : path.posix.normalize(path.posix.join(path.posix.dirname(file), decoded));
  } catch {
    errors.push(`${file}: invalid link ${url}`);
    return;
  }
  const directory = destination.replace(/\/$/, '');
  if (!files.has(destination) && !directories.has(directory)) {
    errors.push(`${file}: missing local link ${url}`);
  }
}

function checkExamples(files) {
  const cabinet = project('./desk/materials/studio/composer/design.js');
  const instrument = project('./desk/materials/studio/library/scenes/engine.js');
  const dial = project('./desk/materials/studio/patterns/engine.js');
  const examples = project('./examples/constellate/gallery.js')(cabinet, instrument, dial);
  const expected = new Set();
  for (const { id, field, variants } of examples) {
    assert.equal(variants.length, 2, `${id} must have two variants`);
    const [first, second] = variants.map(({ spec }) => spec);
    assert.notDeepEqual(first.values[field], second.values[field], `${id} must change ${field}`);
    assert.deepEqual(first.values, { ...second.values, [field]: first.values[field] },
      `${id} must change only the editable value ${field}`);
    assert.deepEqual(first.locks, second.locks, `${id} must preserve its locks`);
    for (const { file, spec } of variants) {
      const name = `examples/constellate/${file}`;
      expected.add(name);
      assert(files.has(name), `${name} must be included in the release`);
      assert.deepEqual(JSON.parse(fs.readFileSync(path.join(root, name), 'utf8')), spec,
        `${name} differs from its gallery variant`);
    }
  }
  assert.equal(expected.size, 6, 'The gallery must provide six editable examples');
  assert.deepEqual(new Set([...files].filter(file => /^examples\/constellate\/[^/]+\.json$/.test(file))),
    expected, 'The sample directory must contain the six gallery variants');
}

const files = new Set(releaseFiles());
const directories = new Set(['.']);
for (const file of files) {
  let directory = path.posix.dirname(file);
  while (!directories.has(directory)) {
    directories.add(directory);
    directory = path.posix.dirname(directory);
  }
}
for (const file of files) {
  if (excluded(file)) {
    errors.push(`Private or generated path included: ${file}`);
    continue;
  }
  const absolute = path.join(root, file);
  const stat = fs.lstatSync(absolute, { throwIfNoEntry: false });
  if (!stat?.isFile()) {
    errors.push(`Expected a regular release file: ${file}`);
    continue;
  }
  const font = fontNotices.find(([pattern]) => pattern.test(path.posix.basename(file)));
  if (font) {
    const [, name, expected] = font;
    checkFontNotice(file, files, path.posix.join(path.posix.dirname(file), name), expected);
  }
  const ext = path.extname(file).toLowerCase();
  if (!/^(?:\.md|\.html|\.css|\.json|\.[cm]?js|\.py|\.ps1|\.cmd|\.txt|\.ya?ml)$/.test(ext)) continue;
  const content = fs.readFileSync(absolute, 'utf8');
  if (machinePath.test(content)) errors.push(`${file}: machine-specific absolute path`);
  // Packaged Markdown is displayed as plain text. Its developer links refer to the source repository.
  if (!packaged || ext !== '.md') {
    for (const url of links(ext, content)) checkLink(file, url, files, directories);
  }
}

// The optional portable trial packs Cinzel inside its editable Blender scenes.
const sceneTrial = 'output/nocturne/scene-trial';
if (files.has(`${sceneTrial}/index.html`)) {
  checkFontNotice(`${sceneTrial}/index.html`, files, `${sceneTrial}/fonts/OFL-Cinzel.txt`, cinzelNotice);
}

try {
  checkExamples(files);
} catch (error) {
  errors.push(error.message);
}

if (errors.length) {
  console.error([...new Set(errors)].join('\n'));
  process.exitCode = 1;
} else {
  console.log(`Checked ${files.size} release files and all six editable examples.`);
}
