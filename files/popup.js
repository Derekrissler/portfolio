const btn        = document.getElementById('btn');
const statusEl   = document.getElementById('status');
const countEl    = document.getElementById('count');
const fileNameEl = document.getElementById('file-name');
const changeBtn  = document.getElementById('change-file');

// ── IndexedDB helpers (stores the FileSystemFileHandle) ──────────────────────
function openDB() {
  return new Promise((resolve, reject) => {
    const req = indexedDB.open('SaveToExcel', 1);
    req.onupgradeneeded = () => req.result.createObjectStore('handles');
    req.onsuccess = () => resolve(req.result);
    req.onerror  = () => reject(req.error);
  });
}
async function dbGet(key) {
  const db = await openDB();
  return new Promise(resolve => {
    const req = db.transaction('handles').objectStore('handles').get(key);
    req.onsuccess = () => resolve(req.result ?? null);
    req.onerror   = () => resolve(null);
  });
}
async function dbSet(key, val) {
  const db = await openDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction('handles', 'readwrite');
    tx.objectStore('handles').put(val, key);
    tx.oncomplete = resolve;
    tx.onerror    = reject;
  });
}
async function dbDel(key) {
  const db = await openDB();
  return new Promise((resolve, reject) => {
    const tx = db.transaction('handles', 'readwrite');
    tx.objectStore('handles').delete(key);
    tx.oncomplete = resolve;
    tx.onerror    = reject;
  });
}

// ── File handle management ────────────────────────────────────────────────────
async function getReadyHandle() {
  let handle = await dbGet('fileHandle');
  if (handle) {
    const perm = await handle.queryPermission({ mode: 'readwrite' });
    if (perm === 'granted') return handle;
    const req = await handle.requestPermission({ mode: 'readwrite' });
    if (req === 'granted') return handle;
  }
  // No handle or permission denied — show file picker
  handle = await window.showSaveFilePicker({
    suggestedName: 'cards.xlsx',
    types: [{ description: 'Excel Files', accept: { 'application/vnd.openxmlformats-officedocument.spreadsheetml.sheet': ['.xlsx'] } }]
  });
  await dbSet('fileHandle', handle);
  return handle;
}

// ── Read existing cards from the Excel file ───────────────────────────────────
function parseCardsFromBuffer(buffer) {
  const wb   = XLSX.read(new Uint8Array(buffer), { type: 'array' });
  const ws   = wb.Sheets[wb.SheetNames[0]];
  if (!ws) return [];
  const rows = XLSX.utils.sheet_to_json(ws, { header: 1 });
  const skip = new Set(['Card Name', 'Total Spent', 'Total Sales', 'Total Profit', '']);
  return rows
    .slice(1) // skip header row
    .filter(r => r[0] && !skip.has(String(r[0]).trim()))
    .map(r => ({
      name: String(r[0] ?? '').trim(),
      cost: String(r[1] ?? ''),
      bid:  String(r[2] ?? '')
    }));
}

// Normalize dollar values for comparison so "$10.00" === "10" === 10
const norm = v => parseFloat(String(v).replace(/[^0-9.]/g, '') || '0').toFixed(2);
const cardKey = c => `${c.name}|${norm(c.cost)}|${norm(c.bid)}`;

// ── Build Excel buffer ────────────────────────────────────────────────────────
function buildExcelBuffer(allCards) {
  const parseDollar = s => parseFloat(String(s).replace(/[^0-9.]/g, '')) || 0;
  const lastDataRow = allCards.length + 1;

  const wsData = [
    ['Card Name', 'Cost', 'Sale Price'],
    ...allCards.map(c => [c.name, parseDollar(c.cost), parseDollar(c.bid)]),
  ];

  const ws = XLSX.utils.aoa_to_sheet(wsData);
  ws['!cols'] = [{ wch: 55 }, { wch: 14 }, { wch: 14 }, { wch: 4 }, { wch: 16 }, { wch: 14 }];

  const ref = XLSX.utils.decode_range(ws['!ref']);
  ref.e.c = Math.max(ref.e.c, 5);
  ws['!ref'] = XLSX.utils.encode_range(ref);

  const M = { style: 'medium', color: { rgb: 'FF000000' } };
  const T = { style: 'thin',   color: { rgb: 'FF000000' } };
  const MONEY = '"$"#,##0.00';

  for (let r = 0; r < lastDataRow; r++) {
    for (let c = 0; c < 3; c++) {
      const addr = XLSX.utils.encode_cell({ r, c });
      if (!ws[addr]) ws[addr] = { t: 's', v: '' };
      ws[addr].s = {
        font:      r === 0 ? { bold: true, sz: 11 } : { sz: 11 },
        fill:      r === 0 ? { patternType: 'solid', fgColor: { rgb: 'FFD9E1F2' } } : undefined,
        alignment: r === 0 ? { horizontal: 'center', vertical: 'center' } : { vertical: 'center' },
        numFmt:    c > 0 && r > 0 ? MONEY : undefined,
        border: {
          top:    r === 0 ? M : T,
          bottom: r === 0 || r === lastDataRow - 1 ? M : T,
          left:   c === 0 ? M : T,
          right:  c === 2 ? M : T,
        },
      };
    }
  }

  const labels   = ['Total Spent', 'Total Sales', 'Total Profit'];
  const formulas = [
    `SUM(B2:B${lastDataRow})`,
    `SUM(C2:C${lastDataRow})`,
    `SUM(C2:C${lastDataRow})-SUM(B2:B${lastDataRow})`,
  ];
  for (let i = 0; i < 3; i++) {
    const lAddr = XLSX.utils.encode_cell({ r: i, c: 4 });
    const vAddr = XLSX.utils.encode_cell({ r: i, c: 5 });
    ws[lAddr] = { t: 's', v: labels[i] };
    ws[vAddr] = { t: 'n', f: formulas[i], v: 0 };
    const topB = i === 0 ? M : T, botB = i === 2 ? M : T;
    ws[lAddr].s = { font: { bold: true, sz: 11 }, fill: { patternType: 'solid', fgColor: { rgb: 'FFF2F2F2' } }, alignment: { vertical: 'center' }, border: { top: topB, bottom: botB, left: M, right: T } };
    ws[vAddr].s = { font: { sz: 11 }, fill: { patternType: 'solid', fgColor: { rgb: 'FFF2F2F2' } }, alignment: { vertical: 'center' }, numFmt: MONEY, border: { top: topB, bottom: botB, left: T, right: M } };
  }

  const wb = XLSX.utils.book_new();
  XLSX.utils.book_append_sheet(wb, ws, 'Cards');
  return XLSX.write(wb, { bookType: 'xlsx', type: 'array', cellStyles: true });
}

// ── Write buffer to file handle ───────────────────────────────────────────────
async function writeToHandle(handle, buffer) {
  const writable = await handle.createWritable();
  await writable.write(buffer);
  await writable.close();
}

// ── On popup open: show linked file name + card count ────────────────────────
async function init() {
  const handle = await dbGet('fileHandle');
  if (!handle) return;
  fileNameEl.textContent = handle.name;
  const perm = await handle.queryPermission({ mode: 'readwrite' });
  if (perm !== 'granted') { countEl.textContent = '(click Save to restore access)'; return; }
  try {
    const file = await handle.getFile();
    const cards = file.size > 0 ? parseCardsFromBuffer(await file.arrayBuffer()) : [];
    countEl.textContent = `${cards.length} cards in file`;
  } catch { countEl.textContent = '(file not found — will be recreated)'; }
}
init();

// ── Change file ───────────────────────────────────────────────────────────────
changeBtn.addEventListener('click', async () => {
  await dbDel('fileHandle');
  fileNameEl.textContent = 'No file linked';
  countEl.textContent = '';
  statusEl.className = '';
  statusEl.textContent = 'File unlinked. Click Save to pick a new file.';
});

// ── Save button ───────────────────────────────────────────────────────────────
btn.addEventListener('click', async () => {
  btn.disabled = true;
  statusEl.className = '';
  statusEl.textContent = 'Connecting to file...';

  try {
    let handle;
    try {
      handle = await getReadyHandle();
    } catch (e) {
      statusEl.textContent = e.name === 'AbortError' ? 'Cancelled.' : 'Error: ' + e.message;
      return;
    }
    fileNameEl.textContent = handle.name;

    // Read CURRENT state of the file — this is the source of truth
    statusEl.textContent = 'Reading file...';
    let existingCards = [];
    try {
      const file = await handle.getFile();
      if (file.size > 0) existingCards = parseCardsFromBuffer(await file.arrayBuffer());
    } catch { existingCards = []; }

    statusEl.textContent = 'Scraping...';
    const [tab] = await chrome.tabs.query({ active: true, currentWindow: true });
    const [{ result: scraped }] = await chrome.scripting.executeScript({
      target: { tabId: tab.id },
      func: async () => {
        function scrapeDoc(doc) {
          const titleEls = [...doc.querySelectorAll('a.title.hidden-sm.hidden-md.hidden-lg')];
          const bids  = [...doc.querySelectorAll('span.high-bid')].map(el => el.getAttribute('data-high-bid') || el.innerText.trim());
          const costs = [...doc.querySelectorAll('div.col-xs-12 p')].filter(p => p.innerText.includes('Consignor Cost:')).map(p => p.innerText.replace('Consignor Cost:', '').trim());
          return titleEls.map((el, i) => ({ name: el.innerText.trim(), cost: costs[i] ?? '', bid: bids[i] ?? '' }));
        }
        function findNextHref(doc, base) {
          for (const sel of ['a[rel="next"]', '.pagination li.next a', '.pagination .next a', '.pager .next a']) {
            const el = doc.querySelector(sel); if (el) { const h = el.getAttribute('href'); return h ? new URL(h, base).href : null; }
          }
          for (const el of doc.querySelectorAll('.pagination a, .pager a')) {
            const t = el.innerText.trim().toLowerCase();
            if (['next','›','»','next »'].includes(t)) { const h = el.getAttribute('href'); return h ? new URL(h, base).href : null; }
          }
          return null;
        }
        const all = scrapeDoc(document);
        let url = location.href, next = findNextHref(document, url);
        while (next) {
          const doc = new DOMParser().parseFromString(await (await fetch(next, { credentials: 'include' })).text(), 'text/html');
          const rows = scrapeDoc(doc); if (!rows.length) break;
          all.push(...rows); url = next; next = findNextHref(doc, url);
        }
        return all;
      }
    });

    if (!scraped || scraped.length === 0) {
      statusEl.className = 'error';
      statusEl.textContent = 'No cards found on this page.';
      return;
    }

    // Deduplicate against WHAT IS IN THE FILE (not internal storage)
    const existingKeys = new Set(existingCards.map(cardKey));
    const newCards     = scraped.filter(c => !existingKeys.has(cardKey(c)));
    const dupeCount    = scraped.length - newCards.length;
    const allCards     = [...existingCards, ...newCards];

    countEl.textContent = `${allCards.length} cards in file`;

    if (newCards.length === 0) {
      statusEl.className = 'ok';
      statusEl.textContent = `No new cards · ${allCards.length} total`;
      return;
    }

    const parts = [`${newCards.length} new`];
    if (dupeCount > 0) parts.push(`${dupeCount} skipped`);
    statusEl.textContent = `${parts.join(' · ')} — close the file in Excel, then click Save.`;

    const dlBtn = document.createElement('button');
    dlBtn.textContent = 'Save';
    dlBtn.style.cssText = 'width:100%;padding:8px;margin-top:8px;background:#188038;color:white;border:none;border-radius:4px;cursor:pointer;font-size:13px;';
    document.getElementById('footer').before(dlBtn);

    dlBtn.addEventListener('click', async () => {
      dlBtn.disabled = true;
      dlBtn.textContent = 'Saving...';
      try {
        await writeToHandle(handle, buildExcelBuffer(allCards));
        dlBtn.remove();
        statusEl.className = 'ok';
        statusEl.textContent = `Saved! ${newCards.length} new · ${allCards.length} total`;
        countEl.textContent = `${allCards.length} cards in file`;
      } catch {
        dlBtn.disabled = false;
        dlBtn.textContent = 'Save';
        statusEl.className = 'error';
        statusEl.textContent = 'Save failed — close the file in Excel first.';
      }
    });

  } catch (e) {
    statusEl.className = 'error';
    statusEl.textContent = 'Error: ' + e.message;
  } finally {
    btn.disabled = false;
  }
});
