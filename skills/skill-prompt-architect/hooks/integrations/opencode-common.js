// Generated plugin uses fixed, user-owned executable and settings paths.
import { execFile } from 'node:child_process';
// __SPA_CONFIG__ is replaced with a JSON literal by the explicit installer.
const cfg = __SPA_CONFIG__;
async function activation(prompt, eventName) {
  if (typeof prompt !== 'string' || !prompt.trim()) return '';
  try {
    // execFile does not expose stdin via an option; use the child directly below.
    return await new Promise((resolve) => {
      let settled = false;
      const done = value => { if (!settled) { settled = true; resolve(value); } };
      const child = execFile(cfg.python, [cfg.script, cfg.host, cfg.settings],
        { timeout: 4000, maxBuffer: 65536, windowsHide: true, encoding: 'utf8' },
        (err, stdout) => {
          if (err) { console.warn('Skill Prompt Architect: hook unavailable; original request preserved.'); return done(''); }
          try {
            const parsed = JSON.parse(stdout);
            if (parsed.notice) console.warn('Skill Prompt Architect: hook unavailable; original request preserved.');
            done(typeof parsed.additional_context === 'string' ? parsed.additional_context : '');
          } catch { done(''); }
        });
      child.stdin?.on('error', () => done(''));
      child.stdin?.end(JSON.stringify({hook_event_name: eventName, prompt}), 'utf8');
    });
  } catch { return ''; }
}
