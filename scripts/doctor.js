// doctor.js — Checks that all pipeline dependencies are installed and configured

const { execSync } = require('child_process');

const checks = [
  { name: 'Node.js', cmd: 'node --version' },
  { name: 'Python', cmd: 'python --version' },
  { name: 'uipro-cli', cmd: 'uipro --version' },
  { name: 'gcloud', cmd: 'gcloud --version' },
  { name: 'npx', cmd: 'npx --version' },
];

const envKeys = [
  'GEMINI_API_KEY',
  'GCP_PROJECT_ID',
  'TWENTY_FIRST_API_KEY',
];

console.log('\n========================================');
console.log('  AI UI Pipeline — Doctor');
console.log('========================================\n');

let allGood = true;

// Check CLI tools
console.log('CLI Tools:');
for (const check of checks) {
  try {
    const result = execSync(check.cmd, { stdio: 'pipe' }).toString().trim().split('\n')[0];
    console.log(`  ✅  ${check.name}: ${result}`);
  } catch {
    console.log(`  ❌  ${check.name}: NOT FOUND`);
    allGood = false;
  }
}

// Check .env
console.log('\nEnvironment Keys:');
require('dotenv').config();
for (const key of envKeys) {
  if (process.env[key] && process.env[key] !== `your_${key.toLowerCase()}_here`) {
    console.log(`  ✅  ${key}: set`);
  } else {
    console.log(`  ❌  ${key}: missing — see docs/KEYS_NEEDED.md`);
    allGood = false;
  }
}

console.log('');
if (allGood) {
  console.log('  ✅  All checks passed. Pipeline is ready.\n');
} else {
  console.log('  ⚠️   Some checks failed. See above and consult docs/SETUP.md\n');
  process.exit(1);
}
