/* ==========================================================================
   Daily Grace Verse (daily-verse-en) — app logic
   · 100% in-browser (no network requests · no server storage · no login)
   · topic verse draw · one-line reflection & prayer prompt
   · Canvas Scripture card PNG (story 1080×1920 / square 1080×1080)
   · private gratitude & prayer journal in localStorage
   ========================================================================== */
(function () {
  'use strict';

  var DATA = window.DAILY_GRACE_DATA || { topics: [], verses: [] };
  var CFG = window.DAILY_GRACE_CONFIG || {};
  var PREFIX = CFG.storagePrefix || 'dailygrace.en.v1';
  var JOURNAL_KEY = PREFIX + '.journal';

  var TOPIC_MAP = {};
  DATA.topics.forEach(function (t) { TOPIC_MAP[t.id] = t; });

  function $(sel, root) { return (root || document).querySelector(sel); }
  function $$(sel, root) { return Array.prototype.slice.call((root || document).querySelectorAll(sel)); }
  function el(tag, cls, text) {
    var n = document.createElement(tag);
    if (cls) n.className = cls;
    if (text != null) n.textContent = text;
    return n;
  }

  /* ---------------- date helpers ---------------- */
  function pad2(n) { return (n < 10 ? '0' : '') + n; }
  function dateKey(d) { return d.getFullYear() + '-' + pad2(d.getMonth() + 1) + '-' + pad2(d.getDate()); }
  function parseDateKey(key) {
    var m = /^(\d{4})-(\d{2})-(\d{2})$/.exec(key || '');
    if (!m) return null;
    var d = new Date(Number(m[1]), Number(m[2]) - 1, Number(m[3]));
    if (d.getMonth() !== Number(m[2]) - 1 || d.getDate() !== Number(m[3])) return null;
    return d;
  }
  var WEEKDAYS = ['Sunday', 'Monday', 'Tuesday', 'Wednesday', 'Thursday', 'Friday', 'Saturday'];
  var MONTHS = ['January', 'February', 'March', 'April', 'May', 'June', 'July', 'August', 'September', 'October', 'November', 'December'];
  var MONTHS_SHORT = ['Jan', 'Feb', 'Mar', 'Apr', 'May', 'Jun', 'Jul', 'Aug', 'Sep', 'Oct', 'Nov', 'Dec'];
  function formatFullDate(d) {
    return WEEKDAYS[d.getDay()] + ', ' + MONTHS[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear();
  }
  function formatShortDate(key) {
    var d = parseDateKey(key);
    if (!d) return key;
    return MONTHS_SHORT[d.getMonth()] + ' ' + d.getDate() + ', ' + d.getFullYear();
  }
  function todayKey() { return dateKey(new Date()); }

  /* ---------------- state ---------------- */
  var state = {
    topic: 'all',
    verse: null,
    journalDate: todayKey(),
    journalStatusTimer: null,
    toastTimer: null
  };

  /* ---------------- verse logic ---------------- */
  function hashString(str) {
    var h = 2166136261;
    for (var i = 0; i < str.length; i++) {
      h ^= str.charCodeAt(i);
      h = Math.imul(h, 16777619);
    }
    return h >>> 0;
  }

  function dailyVerse() {
    var idx = hashString('daily-grace-verse|' + todayKey()) % DATA.verses.length;
    return DATA.verses[idx];
  }

  function pickRandom(topic, excludeId) {
    var pool = DATA.verses.filter(function (v) { return topic === 'all' || v.topic === topic; });
    if (pool.length > 1 && excludeId) {
      var filtered = pool.filter(function (v) { return v.id !== excludeId; });
      if (filtered.length) pool = filtered;
    }
    return pool[Math.floor(Math.random() * pool.length)];
  }

  function topicLabel(id) { return TOPIC_MAP[id] ? TOPIC_MAP[id].label : ''; }

  function renderVerse(v, tagText) {
    state.verse = v;
    $('#verseText').textContent = v.text;
    $('#verseRef').textContent = v.ref;
    $('#verseReflection').textContent = v.reflection;
    $('#versePrayer').textContent = v.prayer;
    $('#verseTopicTag').textContent = tagText || topicLabel(v.topic);
    var textEl = $('#verseText');
    textEl.style.animation = 'none';
    void textEl.offsetWidth;
    textEl.style.animation = '';
    $('#verseCard').setAttribute('data-verse-id', v.id);
  }

  function drawVerse(fromTopicChange) {
    var v = pickRandom(state.topic, state.verse ? state.verse.id : null);
    var tag = fromTopicChange ? (topicLabel(state.topic) || "Today's Grace") : (state.topic === 'all' ? "Today's Grace" : topicLabel(state.topic));
    renderVerse(v, tag);
    return v;
  }

  function renderTopics() {
    var bar = $('#topicBar');
    bar.innerHTML = '';
    DATA.topics.forEach(function (t) {
      var b = el('button', 'theme-tab', t.label);
      b.type = 'button';
      b.setAttribute('role', 'tab');
      b.setAttribute('data-topic', t.id);
      b.setAttribute('aria-selected', t.id === state.topic ? 'true' : 'false');
      b.setAttribute('title', t.hint || t.label);
      b.addEventListener('click', function () {
        state.topic = t.id;
        $$('.theme-tab', bar).forEach(function (x) { x.setAttribute('aria-selected', x === b ? 'true' : 'false'); });
        drawVerse(true);
        b.scrollIntoView({ block: 'nearest', inline: 'center', behavior: 'smooth' });
      });
      bar.appendChild(b);
    });
  }

  /* ---------------- toast / copy ---------------- */
  function toast(msg) {
    var t = $('#toast');
    if (!t) return;
    t.textContent = msg;
    t.classList.add('show');
    clearTimeout(state.toastTimer);
    state.toastTimer = setTimeout(function () { t.classList.remove('show'); }, 2400);
  }

  function verseShareText(v) {
    return '“' + v.text + '”\n' + v.ref + ' (WEB)\n\nReflection · ' + v.reflection + '\nPrayer · ' + v.prayer + '\n\n— Daily Grace Verse';
  }

  function copyText(text) {
    if (navigator.clipboard && navigator.clipboard.writeText) {
      return navigator.clipboard.writeText(text).then(function () { return true; }).catch(function () { return legacyCopy(text); });
    }
    return Promise.resolve(legacyCopy(text));
  }
  function legacyCopy(text) {
    try {
      var ta = document.createElement('textarea');
      ta.value = text;
      ta.setAttribute('readonly', '');
      ta.style.position = 'fixed';
      ta.style.opacity = '0';
      document.body.appendChild(ta);
      ta.select();
      var ok = document.execCommand('copy');
      document.body.removeChild(ta);
      return ok;
    } catch (e) { return false; }
  }

  /* ==========================================================================
     Scripture card canvas (1080×1920 story / 1080×1080 square)
     ========================================================================== */
  var C = {
    bg: '#FBF3EE', paper: '#FFFBF8', ink: '#3D3A44', soft: '#5B5661',
    blue: '#5F7C95', blueSoft: '#7E97AE', bluePale: '#DCE5ED',
    blush: '#EBD3C8', blushDeep: '#C99D8C', rule: '#B9C8D6', muted: '#8C857F',
    foot: '#A69E98', tape: 'rgba(226,203,185,0.92)'
  };
  var F_SERIF = "Georgia,'Iowan Old Style','Palatino Linotype','Book Antiqua','Liberation Serif','DejaVu Serif','Times New Roman',serif";
  var F_SANS = "-apple-system,BlinkMacSystemFont,'Segoe UI',Roboto,'Helvetica Neue',Arial,'Liberation Sans',sans-serif";

  function roundRect(ctx, x, y, w, h, r) {
    r = Math.min(r, w / 2, h / 2);
    ctx.beginPath();
    ctx.moveTo(x + r, y);
    ctx.arcTo(x + w, y, x + w, y + h, r);
    ctx.arcTo(x + w, y + h, x, y + h, r);
    ctx.arcTo(x, y + h, x, y, r);
    ctx.arcTo(x, y, x + w, y, r);
    ctx.closePath();
  }

  function wrapLines(ctx, text, maxWidth) {
    var words = String(text).split(/\s+/).filter(Boolean);
    var lines = [];
    var line = '';
    for (var i = 0; i < words.length; i++) {
      var word = words[i];
      var test = line ? line + ' ' + word : word;
      if (ctx.measureText(test).width <= maxWidth) { line = test; continue; }
      if (line) { lines.push(line); line = ''; }
      if (ctx.measureText(word).width <= maxWidth) {
        line = word;
      } else {
        var chunk = '';
        for (var j = 0; j < word.length; j++) {
          var t = chunk + word[j];
          if (chunk && ctx.measureText(t).width > maxWidth) { lines.push(chunk); chunk = word[j]; } else { chunk = t; }
        }
        line = chunk;
      }
    }
    if (line) lines.push(line);
    return lines;
  }

  function spacedText(ctx, text, x, y, spacing) {
    var chars = Array.from(text);
    var widths = chars.map(function (c) { return ctx.measureText(c).width; });
    var total = widths.reduce(function (a, b) { return a + b; }, 0) + spacing * (chars.length - 1);
    var cx = x - total / 2;
    ctx.textAlign = 'left';
    ctx.textBaseline = 'middle';
    for (var i = 0; i < chars.length; i++) {
      ctx.fillText(chars[i], cx, y);
      cx += widths[i] + spacing;
    }
  }

  function computeCardOps(ctx, v, format, scale) {
    var story = format === 'story';
    var maxW = story ? 800 : 820;
    var ops = [];
    var y = 0;

    // monogram badge
    var badge = story ? 86 : 62;
    ops.push({ t: 'badge', y: y, size: badge });
    y += badge + (story ? 22 : 14);

    // brand wordmark
    var brandSize = story ? 25 : 19;
    ops.push({ t: 'brand', text: 'DAILY GRACE VERSE', y: y, size: brandSize, spacing: story ? 7 : 5 });
    y += brandSize + (story ? 52 : 30);

    // verse
    var verseSize = Math.round((story ? 70 : 49) * scale);
    ctx.font = '400 ' + verseSize + 'px ' + F_SERIF;
    var vLines = wrapLines(ctx, v.text, maxW);
    var vLH = Math.round(verseSize * 1.55);
    ops.push({ t: 'lines', lines: vLines, y: y, size: verseSize, lh: vLH, style: 'normal', family: F_SERIF, color: C.ink });
    y += vLines.length * vLH + (story ? 38 : 22);

    // reference
    var refSize = story ? 31 : 25;
    ops.push({ t: 'ref', text: v.ref + '  ·  WEB', y: y, size: refSize });
    y += refSize + (story ? 30 : 18);

    // rule
    ops.push({ t: 'rule', y: y });
    y += 2 + (story ? 42 : 26);

    // reflection
    var noteSize = Math.round((story ? 34 : 27) * scale);
    var labelSize = story ? 22 : 17;
    ctx.font = 'italic 400 ' + noteSize + 'px ' + F_SERIF;
    var rLines = wrapLines(ctx, v.reflection, story ? 780 : 800);
    var nLH = Math.round(noteSize * 1.55);
    ops.push({ t: 'note', label: 'REFLECTION', lines: rLines, y: y, labelSize: labelSize, size: noteSize, lh: nLH });
    y += labelSize + 10 + rLines.length * nLH + (story ? 26 : 16);

    // prayer
    ctx.font = 'italic 400 ' + noteSize + 'px ' + F_SERIF;
    var pLines = wrapLines(ctx, v.prayer, story ? 780 : 800);
    ops.push({ t: 'note', label: 'PRAYER', lines: pLines, y: y, labelSize: labelSize, size: noteSize, lh: nLH });
    y += labelSize + 10 + pLines.length * nLH;

    return { ops: ops, height: y };
  }

  function renderCardCanvas(v, format) {
    var story = format === 'story';
    var W = 1080;
    var H = story ? 1920 : 1080;
    var canvas = document.createElement('canvas');
    canvas.width = W;
    canvas.height = H;
    var ctx = canvas.getContext('2d');

    // background: blush ivory + dusty blue glow
    ctx.fillStyle = C.bg;
    ctx.fillRect(0, 0, W, H);
    var g1 = ctx.createRadialGradient(W * 0.95, H * 0.02, 10, W * 0.95, H * 0.02, H * 0.62);
    g1.addColorStop(0, 'rgba(220,229,237,0.95)');
    g1.addColorStop(1, 'rgba(220,229,237,0)');
    ctx.fillStyle = g1;
    ctx.fillRect(0, 0, W, H);
    var g2 = ctx.createRadialGradient(W * 0.04, H * 0.98, 10, W * 0.04, H * 0.98, H * 0.55);
    g2.addColorStop(0, 'rgba(235,211,200,0.7)');
    g2.addColorStop(1, 'rgba(235,211,200,0)');
    ctx.fillStyle = g2;
    ctx.fillRect(0, 0, W, H);

    // paper sheet
    ctx.save();
    ctx.shadowColor = 'rgba(72,62,54,0.18)';
    ctx.shadowBlur = 44;
    ctx.shadowOffsetY = 16;
    roundRect(ctx, 40, 40, W - 80, H - 80, 22);
    ctx.fillStyle = 'rgba(255,251,248,0.9)';
    ctx.fill();
    ctx.restore();
    roundRect(ctx, 40, 40, W - 80, H - 80, 22);
    ctx.strokeStyle = 'rgba(126,151,174,0.55)';
    ctx.lineWidth = 2.5;
    ctx.stroke();
    roundRect(ctx, 62, 62, W - 124, H - 124, 12);
    ctx.strokeStyle = 'rgba(201,157,140,0.45)';
    ctx.lineWidth = 1.5;
    ctx.stroke();

    // washi tape at top center
    ctx.save();
    ctx.translate(W / 2, 46);
    ctx.rotate(-0.028);
    ctx.fillStyle = C.tape;
    ctx.fillRect(-92, -18, 184, 36);
    ctx.strokeStyle = 'rgba(160,138,122,0.35)';
    ctx.lineWidth = 1.5;
    ctx.setLineDash([6, 6]);
    ctx.beginPath(); ctx.moveTo(-88, -18); ctx.lineTo(-88, 18); ctx.stroke();
    ctx.beginPath(); ctx.moveTo(88, -18); ctx.lineTo(88, 18); ctx.stroke();
    ctx.restore();

    var maxW = story ? 800 : 820;
    var top = story ? 122 : 60;
    var bottom = story ? 100 : 38;
    var scale = 1;
    var result = null;
    for (var i = 0; i < 16; i++) {
      result = computeCardOps(ctx, v, format, scale);
      if (top + result.height <= H - bottom) break;
      scale -= 0.04;
      if (scale < 0.45) break;
    }
    var startY = top + Math.max(0, (H - top - bottom - result.height) / 2);
    var cx = W / 2;

    result.ops.forEach(function (op) {
      var y = startY + op.y;
      if (op.t === 'badge') {
        roundRect(ctx, cx - op.size / 2, y, op.size, op.size, op.size * 0.26);
        ctx.fillStyle = C.blue;
        ctx.fill();
        ctx.font = '700 ' + Math.round(op.size * 0.42) + 'px ' + F_SERIF;
        ctx.fillStyle = '#FBF3EE';
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText('DG', cx, y + op.size / 2 + 1);
      } else if (op.t === 'brand') {
        ctx.font = '700 ' + op.size + 'px ' + F_SANS;
        ctx.fillStyle = C.blue;
        spacedText(ctx, op.text, cx, y + op.size / 2, op.spacing);
      } else if (op.t === 'lines') {
        ctx.font = op.style + ' 400 ' + op.size + 'px ' + op.family;
        ctx.fillStyle = op.color;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        for (var li = 0; li < op.lines.length; li++) {
          ctx.fillText(op.lines[li], cx, y + op.lh / 2 + li * op.lh);
        }
      } else if (op.t === 'ref') {
        ctx.font = '700 ' + op.size + 'px ' + F_SANS;
        ctx.fillStyle = C.blue;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        ctx.fillText(op.text, cx, y + op.size / 2);
      } else if (op.t === 'rule') {
        ctx.strokeStyle = C.rule;
        ctx.lineWidth = 2.5;
        ctx.lineCap = 'round';
        ctx.beginPath();
        ctx.moveTo(cx - 42, y + 1);
        ctx.lineTo(cx + 42, y + 1);
        ctx.stroke();
      } else if (op.t === 'note') {
        ctx.font = '800 ' + op.labelSize + 'px ' + F_SANS;
        ctx.fillStyle = C.muted;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        spacedText(ctx, op.label, cx, y + op.labelSize / 2, 5);
        ctx.font = 'italic 400 ' + op.size + 'px ' + F_SERIF;
        ctx.fillStyle = C.soft;
        ctx.textAlign = 'center';
        ctx.textBaseline = 'middle';
        var ty = y + op.labelSize + 10;
        for (var mi = 0; mi < op.lines.length; mi++) {
          ctx.fillText(op.lines[mi], cx, ty + op.lh / 2 + mi * op.lh);
        }
      }
    });

    // tiny footer wordmark (minimal)
    ctx.font = '600 ' + (story ? 21 : 16) + 'px ' + F_SANS;
    ctx.fillStyle = C.foot;
    ctx.textAlign = 'center';
    ctx.textBaseline = 'middle';
    ctx.fillText('Daily Grace Verse', cx, H - (story ? 72 : 26));

    return canvas;
  }

  function safeFileBase(v) {
    return 'daily-grace-verse-' + v.id;
  }

  function downloadBlob(blob, filename) {
    var url = URL.createObjectURL(blob);
    var a = document.createElement('a');
    a.href = url;
    a.download = filename;
    document.body.appendChild(a);
    a.click();
    document.body.removeChild(a);
    setTimeout(function () { URL.revokeObjectURL(url); }, 4000);
  }

  var cardDialog = null;
  function openCardDialog() {
    if (!state.verse) return;
    var v = state.verse;
    var story = renderCardCanvas(v, 'story');
    var square = renderCardCanvas(v, 'square');
    ['#cardStory', '#cardSquare'].forEach(function (sel, idx) {
      var target = $(sel);
      var src = idx === 0 ? story : square;
      var tctx = target.getContext('2d');
      target.width = src.width;
      target.height = src.height;
      tctx.clearRect(0, 0, target.width, target.height);
      tctx.drawImage(src, 0, 0);
    });
    cardDialog = cardDialog || $('#cardDialog');
    if (cardDialog && cardDialog.showModal) { if (!cardDialog.open) cardDialog.showModal(); }
    else if (cardDialog) cardDialog.setAttribute('open', '');
  }
  function closeCardDialog() {
    if (!cardDialog) cardDialog = $('#cardDialog');
    if (cardDialog && cardDialog.close) { if (cardDialog.open) cardDialog.close(); }
    else if (cardDialog) cardDialog.removeAttribute('open');
  }

  function saveBlobWithShare(blob, filename) {
    var isMobile = /iPhone|iPad|iPod|Android/i.test(navigator.userAgent);
    var file = null;
    try { file = new File([blob], filename, { type: 'image/png' }); } catch (e) { file = null; }
    if (isMobile && file && navigator.canShare && navigator.canShare({ files: [file] })) {
      navigator.share({ files: [file], title: 'Daily Grace Verse' }).catch(function () { downloadBlob(blob, filename); });
    } else {
      downloadBlob(blob, filename);
    }
    toast('Scripture card saved (' + filename + ')');
  }

  /* ==========================================================================
     Journal (localStorage only)
     ========================================================================== */
  function readJournal() {
    try {
      var raw = localStorage.getItem(JOURNAL_KEY);
      var obj = raw ? JSON.parse(raw) : {};
      return obj && typeof obj === 'object' ? obj : {};
    } catch (e) { return {}; }
  }
  function writeJournal(obj) {
    try { localStorage.setItem(JOURNAL_KEY, JSON.stringify(obj)); return true; } catch (e) { return false; }
  }
  function setJournalStatus(msg, holdMs) {
    var s = $('#journalStatus');
    if (!s) return;
    s.textContent = msg || '';
    clearTimeout(state.journalStatusTimer);
    if (msg) state.journalStatusTimer = setTimeout(function () { s.textContent = ''; }, holdMs || 1800);
  }
  function loadJournalEntry(key) {
    var store = readJournal();
    var entry = store[key] || { gratitude: '', prayer: '' };
    $('#gratitudeInput').value = entry.gratitude || '';
    $('#prayerInput').value = entry.prayer || '';
    state.journalDate = key;
    $('#journalDate').value = key;
    highlightJournalItem();
  }
  function saveJournalEntry() {
    var key = state.journalDate;
    var gratitude = $('#gratitudeInput').value;
    var prayer = $('#prayerInput').value;
    var store = readJournal();
    if (!gratitude.trim() && !prayer.trim()) {
      if (store[key]) delete store[key];
    } else {
      store[key] = { gratitude: gratitude, prayer: prayer, updatedAt: new Date().toISOString() };
    }
    var ok = writeJournal(store);
    setJournalStatus(ok ? 'Saved ✓' : "Couldn't save (browser storage full)");
    renderJournalList();
  }
  function renderJournalList() {
    var store = readJournal();
    var keys = Object.keys(store).filter(function (k) {
      var e = store[k];
      return e && ((e.gratitude && e.gratitude.trim()) || (e.prayer && e.prayer.trim()));
    }).sort().reverse();
    var list = $('#journalList');
    var empty = $('#journalEmpty');
    var count = $('#journalCount');
    list.innerHTML = '';
    count.textContent = String(keys.length);
    if (!keys.length) { empty.hidden = false; return; }
    empty.hidden = true;
    keys.forEach(function (key) {
      var e = store[key];
      var li = el('li', 'saved-item' + (key === state.journalDate ? ' active' : ''));
      li.setAttribute('data-date', key);
      var openBtn = el('button', 'saved-open');
      openBtn.type = 'button';
      openBtn.appendChild(el('span', 'saved-date', formatShortDate(key)));
      var prevText = (e.gratitude && e.gratitude.trim()) ? e.gratitude.trim() : (e.prayer || '').trim();
      if (prevText.length > 44) prevText = prevText.slice(0, 44) + '…';
      openBtn.appendChild(el('span', 'saved-preview', prevText));
      openBtn.addEventListener('click', function () {
        loadJournalEntry(key);
        $('#gratitudeInput').focus();
      });
      var delBtn = el('button', 'saved-delete', '✕');
      delBtn.type = 'button';
      delBtn.setAttribute('aria-label', 'Delete entry for ' + formatShortDate(key));
      delBtn.setAttribute('title', 'Delete entry');
      delBtn.addEventListener('click', function () {
        var st = readJournal();
        delete st[key];
        writeJournal(st);
        if (key === state.journalDate) {
          $('#gratitudeInput').value = '';
          $('#prayerInput').value = '';
        }
        setJournalStatus('Entry deleted');
        renderJournalList();
      });
      li.appendChild(openBtn);
      li.appendChild(delBtn);
      list.appendChild(li);
    });
  }
  function highlightJournalItem() {
    $$('#journalList .saved-item').forEach(function (li) {
      li.classList.toggle('active', li.getAttribute('data-date') === state.journalDate);
    });
  }
  function initJournal() {
    var dateInput = $('#journalDate');
    dateInput.value = todayKey();
    loadJournalEntry(todayKey());
    renderJournalList();
    var saveTimer = null;
    function scheduleSave() {
      clearTimeout(saveTimer);
      setJournalStatus('Saving…', 600);
      saveTimer = setTimeout(saveJournalEntry, 260);
    }
    $('#gratitudeInput').addEventListener('input', scheduleSave);
    $('#prayerInput').addEventListener('input', scheduleSave);
    dateInput.addEventListener('change', function () {
      var key = dateInput.value;
      if (!parseDateKey(key)) { dateInput.value = state.journalDate; return; }
      loadJournalEntry(key);
    });
    $('#journalToday').addEventListener('click', function () {
      loadJournalEntry(todayKey());
      setJournalStatus('Back to today');
    });
  }

  /* ==========================================================================
     Guide slots (prayerPlanner / scriptureCards — both off by default)
     ========================================================================== */
  function renderGuide() {
    var cfg = CFG.guide || {};
    var grid = $('#guideGrid');
    var lead = $('#guideLead');
    if (!grid) return;
    if (lead && cfg.lead) lead.textContent = cfg.lead;
    var slots = cfg.slots || {};
    grid.innerHTML = '';
    Object.keys(slots).forEach(function (key) {
      var s = slots[key];
      if (!s || typeof s !== 'object') return;
      var active = !!s.enabled && !!s.url;
      if (!active && s.showPlaceholder === false) return;
      var node;
      if (active) {
        node = el('a', 'guide-card is-link');
        node.href = s.url;
        node.target = '_blank';
        node.rel = s.rel || 'noopener noreferrer';
      } else {
        node = el('div', 'guide-card is-placeholder');
        node.setAttribute('aria-disabled', 'true');
      }
      if (s.badge) node.appendChild(el('span', 'guide-badge', s.badge));
      if (s.title) node.appendChild(el('h3', 'guide-title', s.title));
      if (s.description) node.appendChild(el('p', 'guide-desc', s.description));
      var meta = el('div', 'guide-meta');
      if (active) {
        if (s.priceLabel) meta.appendChild(el('span', 'guide-price', s.priceLabel));
        if (s.note) meta.appendChild(el('span', 'guide-note', s.note));
        if (s.ctaLabel) meta.appendChild(el('span', 'guide-cta', s.ctaLabel + ' →'));
      } else {
        meta.appendChild(el('span', 'guide-placeholder-note', s.placeholderNote || 'Coming soon'));
      }
      node.appendChild(meta);
      grid.appendChild(node);
    });
    var section = $('#guide');
    if (section && !grid.children.length) section.hidden = true;
  }

  /* ==========================================================================
     Init
     ========================================================================== */
  function init() {
    $('#todayDate').textContent = formatFullDate(new Date());

    renderTopics();
    renderVerse(dailyVerse(), "Today's Grace");

    $('#drawBtn').addEventListener('click', function () {
      drawVerse(false);
      var card = $('#verseCard');
      if (card && card.scrollIntoView) card.scrollIntoView({ block: 'nearest', behavior: 'smooth' });
    });

    $('#copyBtn').addEventListener('click', function () {
      if (!state.verse) return;
      copyText(verseShareText(state.verse)).then(function (ok) {
        toast(ok ? 'Verse copied — paste it into a message or note.' : 'Copy failed. Please select and copy the text manually.');
      });
    });

    $('#cardBtn').addEventListener('click', openCardDialog);
    $('#cardClose').addEventListener('click', closeCardDialog);
    var dlg = $('#cardDialog');
    if (dlg) dlg.addEventListener('click', function (e) { if (e.target === dlg) closeCardDialog(); });
    $('#saveStoryBtn').addEventListener('click', function () {
      if (!state.verse) return;
      renderCardCanvas(state.verse, 'story').toBlob(function (blob) {
        if (!blob) { toast('Could not create the card.'); return; }
        saveBlobWithShare(blob, safeFileBase(state.verse) + '-story.png');
      }, 'image/png');
    });
    $('#saveSquareBtn').addEventListener('click', function () {
      if (!state.verse) return;
      renderCardCanvas(state.verse, 'square').toBlob(function (blob) {
        if (!blob) { toast('Could not create the card.'); return; }
        saveBlobWithShare(blob, safeFileBase(state.verse) + '-square.png');
      }, 'image/png');
    });

    initJournal();
    renderGuide();

    window.DAILY_GRACE_VERSE = {
      version: '1.0.0',
      count: DATA.verses.length,
      topics: DATA.topics.map(function (t) { return t.id; }),
      current: function () { return state.verse; },
      renderCard: renderCardCanvas
    };
  }

  if (document.readyState === 'loading') {
    document.addEventListener('DOMContentLoaded', init);
  } else {
    init();
  }
})();
