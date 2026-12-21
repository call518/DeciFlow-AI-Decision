import { language, t } from './i18n.js';

const run = new URLSearchParams(location.search).get('run');
const refresh = document.getElementById('backlog-refresh');
const status = document.getElementById('backlog-status');
const files = document.getElementById('backlog-files');

function formatBytes(bytes) {
  const units = ['B', 'KiB', 'MiB', 'GiB', 'TiB'];
  let unit = 0;
  while (bytes >= 1024 && unit < units.length - 1) {
    bytes /= 1024;
    unit++;
  }
  return bytes.toLocaleString(language, { maximumFractionDigits: unit ? 1 : 0 }) + ' ' + units[unit];
}

async function handleCheckBacklog() {
  refresh.disabled = true;
  status.className = 'caption';
  status.textContent = t('backlog.checking');
  files.replaceChildren();
  try {
    const response = await fetch(`/api/jobs/${encodeURIComponent(run)}/backlog`, { method: 'POST' });
    if (response.status === 409) {
      status.textContent = t('backlog.inactive');
      return;
    }
    if (!response.ok) throw new Error('Backlog request failed.');
    const data = await response.json();
    const checkedAt = new Date(data.checkedAt).toLocaleString(language);
    status.textContent = t('backlog.checkedAt', { time: checkedAt });
    if (!data.files.length) status.textContent += ' · ' + t('backlog.noFiles');
    for (const file of data.files) {
      const row = document.createElement('div');
      const label = document.createElement('dt');
      const value = document.createElement('dd');
      label.textContent = file.source;
      value.textContent = file.bytes === null
        ? t('backlog.unavailable', { reason: t('backlog.' + file.reason) })
        : t('backlog.pending', { size: formatBytes(file.bytes) });
      row.append(label, value);
      files.append(row);
    }
  } catch {
    status.className = 'error-message';
    status.textContent = t('backlog.failed');
  } finally {
    refresh.disabled = false;
  }
}

refresh.onclick = handleCheckBacklog;
document.getElementById('backlog-close').onclick = () => globalThis.close();
if (run) handleCheckBacklog();
else status.textContent = t('backlog.inactive');
