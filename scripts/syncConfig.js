import { mkdir, readFile, writeFile } from 'node:fs/promises';
import { dirname, resolve } from 'node:path';
import { fileURLToPath } from 'node:url';

const __dirname = dirname(fileURLToPath(import.meta.url));
const projectRoot = resolve(__dirname, '..');
const sourcePath = resolve(projectRoot, 'config/kpi_config.json');
const destDir = resolve(projectRoot, 'public/config');
const destPath = resolve(destDir, 'kpi_config.json');

const validateConfig = (cfg) => {
  const errors = [];
  const expect = (condition, message) => {
    if (!condition) errors.push(message);
  };

  expect(typeof cfg === 'object' && cfg !== null, 'Config must be an object');
  expect(typeof cfg.version === 'string', 'version must be a string');

  const defaults = cfg.defaults || {};
  const aiBudget = defaults.aiBudget || {};
  const dataQuality = defaults.dataQuality || {};

  expect(typeof aiBudget.dailyUsd === 'number', 'defaults.aiBudget.dailyUsd must be a number');
  expect(typeof aiBudget.perCallUsd === 'number', 'defaults.aiBudget.perCallUsd must be a number');
  expect(typeof aiBudget.maxTokens === 'number', 'defaults.aiBudget.maxTokens must be a number');

  expect(typeof dataQuality.minCompleteness === 'number', 'defaults.dataQuality.minCompleteness must be a number');
  expect(typeof dataQuality.maxAgeDays === 'number', 'defaults.dataQuality.maxAgeDays must be a number');

  expect(typeof cfg.datasets === 'object' && cfg.datasets !== null, 'datasets must be an object');
  Object.entries(cfg.datasets || {}).forEach(([key, ds]) => {
    expect(typeof ds.path === 'string', `datasets.${key}.path must be a string`);
    expect(typeof ds.primaryKey === 'string', `datasets.${key}.primaryKey must be a string`);
    expect(Array.isArray(ds.dateFields), `datasets.${key}.dateFields must be an array`);
    expect(Array.isArray(ds.requiredFields), `datasets.${key}.requiredFields must be an array`);
  });

  expect(Array.isArray(cfg.kpis) && cfg.kpis.length > 0, 'kpis must be a non-empty array');
  (cfg.kpis || []).forEach((kpi, idx) => {
    expect(typeof kpi.id === 'string', `kpis[${idx}].id must be a string`);
    expect(typeof kpi.name === 'string', `kpis[${idx}].name must be a string`);
    expect(typeof kpi.source === 'string', `kpis[${idx}].source must be a string`);
    expect(typeof kpi.uom === 'string', `kpis[${idx}].uom must be a string`);

    const target = kpi.target || {};
    expect(['<=', '>='].includes(target.operator), `kpis[${idx}].target.operator must be '<=' or '>='`);
    expect(typeof target.value === 'number', `kpis[${idx}].target.value must be a number`);

    expect(Array.isArray(kpi.periods), `kpis[${idx}].periods must be an array`);
    expect(typeof kpi.calculation === 'string', `kpis[${idx}].calculation must be a string`);
  });

  return errors;
};

const main = async () => {
  let configRaw;
  try {
    configRaw = await readFile(sourcePath, 'utf8');
  } catch (err) {
    console.error('Failed to read config/kpi_config.json:', err.message);
    process.exit(1);
  }

  let config;
  try {
    config = JSON.parse(configRaw);
  } catch (err) {
    console.error('Invalid JSON in config/kpi_config.json:', err.message);
    process.exit(1);
  }

  const errors = validateConfig(config);
  if (errors.length) {
    console.error('Config validation failed:');
    errors.forEach((e) => console.error(`- ${e}`));
    process.exit(1);
  }

  await mkdir(destDir, { recursive: true });
  await writeFile(destPath, JSON.stringify(config, null, 2));
  console.log('Synced config to public/config/kpi_config.json');
};

main().catch((err) => {
  console.error('syncConfig failed:', err);
  process.exit(1);
});
