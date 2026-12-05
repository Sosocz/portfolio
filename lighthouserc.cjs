const desktop = process.env.LH_DEVICE === 'desktop';
const routes = ['', 'off-track/', 'on-track/', 'projets/', 'calendar/', 'mentions-legales/', 'cliptw-studio/', 'cliptw-studio/conditions/', 'cliptw-studio/confidentialite/'];
module.exports = {ci: {
  collect: {
    url: routes.map(route => 'http://127.0.0.1:4173/portfolio/' + route),
    startServerCommand: 'python -m http.server 4173 --bind 127.0.0.1 --directory .quality-build',
    startServerReadyPattern: 'Serving HTTP',
    startServerReadyTimeout: 20000,
    numberOfRuns: 1,
    settings: { ...(desktop ? {preset: 'desktop'} : {}), chromeFlags: '--headless --no-sandbox --disable-dev-shm-usage',
      // Audit stays local. In particular no account profiles or credentials are loaded.
      blockedUrlPatterns: ['https://*'],
      maxWaitForLoad: 45000
    }
  },
  assert: {assertions: {
    'categories:performance': ['error', {minScore: 0.80}],
    'categories:accessibility': ['error', {minScore: 1}],
    'categories:seo': ['error', {minScore: 1}],
    'categories:best-practices': ['error', {minScore: 1}]
  }},
  upload: {target: 'filesystem', outputDir: `reports/lighthouse/${desktop ? 'desktop' : 'mobile'}`}
}};
