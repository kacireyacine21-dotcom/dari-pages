const fs = require('fs');
const path = require('path');

const root = path.resolve(__dirname, '..');
const out = path.join(root, 'www');
const envFile = path.join(root, '.env');
const configKeys = [
  'VITE_SUPABASE_URL',
  'VITE_SUPABASE_ANON_KEY',
  'VITE_GOOGLE_MAPS_API_KEY'
];

function readEnvFile(filePath) {
  if (!fs.existsSync(filePath)) return {};

  return fs.readFileSync(filePath, 'utf8').split(/\r?\n/).reduce((values, line) => {
    const match = line.trim().match(/^(?:export\s+)?([A-Za-z_][A-Za-z0-9_]*)\s*=\s*(.*)$/);
    if (!match) return values;

    let value = match[2].trim();
    if ((value.startsWith('"') && value.endsWith('"')) ||
        (value.startsWith("'") && value.endsWith("'"))) {
      value = value.slice(1, -1);
    } else {
      value = value.replace(/\s+#.*$/, '');
    }

    values[match[1]] = value;
    return values;
  }, {});
}

const fileEnv = readEnvFile(envFile);
const clientConfig = Object.fromEntries(configKeys.map(key => [
  key,
  process.env[key] || fileEnv[key] || ''
]));

fs.rmSync(out, { recursive: true, force: true });
fs.mkdirSync(out, { recursive: true });
const sourceHtml = fs.readFileSync(path.join(root, 'index.html'), 'utf8');
const relativeAssetHtml = sourceHtml
  .replace(/\b(href|src)=(["'])\/(?!\/)([^"']*)\2/gi, (_, attribute, quote, reference) =>
    `${attribute}=${quote}./${reference}${quote}`)
  .replace(/url\((['"]?)\/(?!\/)([^)'"]+)\1\)/gi, (_, quote, reference) =>
    `url(${quote}./${reference}${quote})`);
const configMarker = '<!-- DARI_RUNTIME_CONFIG -->';
if (!relativeAssetHtml.includes(configMarker)) {
  throw new Error(`Missing runtime configuration marker in ${path.join(root, 'index.html')}`);
}

function copyLocalAsset(reference) {
  if (
    !reference ||
    reference.includes('${') ||
    reference.startsWith('#') ||
    reference.startsWith('//') ||
    /^[a-z][a-z\d+.-]*:/i.test(reference)
  ) return;

  const cleanReference = decodeURIComponent(reference.trim().split(/[?#]/, 1)[0]);
  const relativePath = cleanReference.replace(/^\.\/+/, '').replace(/^\/+/, '');
  if (!relativePath) return;

  const sourcePath = path.resolve(root, relativePath);
  if (!sourcePath.startsWith(`${root}${path.sep}`)) {
    throw new Error(`Local asset escapes the project root: ${reference}`);
  }
  if (!fs.existsSync(sourcePath)) {
    throw new Error(`Referenced local asset does not exist: ${reference}`);
  }

  const outputPath = path.join(out, relativePath);
  if (fs.statSync(sourcePath).isDirectory()) {
    fs.cpSync(sourcePath, outputPath, { recursive: true });
  } else {
    fs.mkdirSync(path.dirname(outputPath), { recursive: true });
    fs.copyFileSync(sourcePath, outputPath);
  }
}

for (const reference of ['manifest.webmanifest', 'sw.js']) {
  copyLocalAsset(reference);
}
const manifest = JSON.parse(fs.readFileSync(path.join(root, 'manifest.webmanifest'), 'utf8'));
for (const icon of manifest.icons || []) {
  copyLocalAsset(icon.src);
}
for (const match of relativeAssetHtml.matchAll(/\b(?:href|src)=["']([^"']+)["']/gi)) {
  copyLocalAsset(match[1]);
}
const staticHtml = relativeAssetHtml.replace(/<script\b[^>]*>[\s\S]*?<\/script>/gi, '');
const cssSources = [
  ...Array.from(staticHtml.matchAll(/<style\b[^>]*>([\s\S]*?)<\/style>/gi), match => match[1]),
  ...Array.from(staticHtml.matchAll(/\bstyle=(["'])(.*?)\1/gi), match => match[2])
];
for (const cssSource of cssSources) {
  for (const match of cssSource.matchAll(/url\(\s*(['"]?)([^)'"]+)\1\s*\)/gi)) {
    copyLocalAsset(match[2]);
  }
}

const builtHtml = relativeAssetHtml.replace(
  configMarker,
  `<script>window.DARI_CONFIG = ${JSON.stringify(clientConfig).replace(/</g, '\\u003c')};</script>`
);
fs.writeFileSync(path.join(out, 'index.html'), builtHtml);
fs.writeFileSync(path.join(out, '.nojekyll'), '');

console.log('تم إنشاء مجلد النشر www/ وجميع الأصول المحلية المشار إليها');
