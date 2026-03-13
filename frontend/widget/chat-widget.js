(function () {
  'use strict';

  var config = window.KnowledgeWidgetConfig || {};
  var API_URL = (config.apiUrl || 'http://localhost:8000').replace(/\/$/, '');
  var TITLE = config.title || 'AI Assistant';
  var PRIMARY = config.primaryColor || '#1A56DB';
  var POSITION = config.position || 'bottom-right';

  var sessionId = sessionStorage.getItem('kw_session_id') || null;

  /* ── Styles ── */
  var style = document.createElement('style');
  style.textContent = [
    '#kw-badge{position:fixed;z-index:99999;width:56px;height:56px;border-radius:50%;background:' + PRIMARY + ';color:#fff;border:none;cursor:pointer;display:flex;align-items:center;justify-content:center;box-shadow:0 4px 24px rgba(0,0,0,.18);transition:transform .15s,box-shadow .15s;}',
    '#kw-badge:hover{transform:scale(1.07);box-shadow:0 8px 32px rgba(0,0,0,.22);}',
    '#kw-badge svg{width:24px;height:24px;fill:none;stroke:#fff;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;}',
    POSITION === 'bottom-left' ? '#kw-badge{bottom:24px;left:24px;}#kw-window{bottom:90px;left:24px;}' : '#kw-badge{bottom:24px;right:24px;}#kw-window{bottom:90px;right:24px;}',
    '#kw-window{position:fixed;z-index:99998;width:370px;height:540px;background:#f8fafc;border-radius:18px;box-shadow:0 16px 48px rgba(0,0,0,.15);display:flex;flex-direction:column;overflow:hidden;font-family:system-ui,sans-serif;animation:kwSlideUp .22s cubic-bezier(.16,1,.3,1);}',
    '@keyframes kwSlideUp{from{opacity:0;transform:translateY(14px) scale(.97)}to{opacity:1;transform:none}}',
    '#kw-header{background:' + PRIMARY + ';padding:14px 16px;display:flex;align-items:center;justify-content:space-between;flex-shrink:0;}',
    '#kw-header-title{color:#fff;font-weight:600;font-size:14px;}',
    '#kw-header-sub{color:rgba(255,255,255,.65);font-size:11px;margin-top:1px;}',
    '#kw-header-actions{display:flex;gap:4px;}',
    '.kw-icon-btn{background:none;border:none;cursor:pointer;padding:6px;border-radius:8px;color:rgba(255,255,255,.7);display:flex;align-items:center;justify-content:center;transition:background .15s;}',
    '.kw-icon-btn:hover{background:rgba(255,255,255,.15);color:#fff;}',
    '.kw-icon-btn svg{width:16px;height:16px;fill:none;stroke:currentColor;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;}',
    '#kw-messages{flex:1;overflow-y:auto;padding:12px;display:flex;flex-direction:column;gap:10px;}',
    '#kw-messages::-webkit-scrollbar{width:4px;}#kw-messages::-webkit-scrollbar-track{background:transparent;}#kw-messages::-webkit-scrollbar-thumb{background:#e2e8f0;border-radius:4px;}',
    '.kw-msg{max-width:82%;border-radius:16px;padding:10px 13px;font-size:13px;line-height:1.55;word-break:break-word;}',
    '.kw-msg-user{background:' + PRIMARY + ';color:#fff;border-bottom-right-radius:4px;align-self:flex-end;}',
    '.kw-msg-assistant{background:#fff;color:#1f2937;border:1px solid #f1f5f9;box-shadow:0 1px 4px rgba(0,0,0,.06);border-bottom-left-radius:4px;align-self:flex-start;}',
    '.kw-sources{margin-top:8px;padding-top:8px;border-top:1px solid #f1f5f9;font-size:11px;color:#6b7280;}',
    '.kw-source-item{display:flex;align-items:flex-start;gap:5px;margin-top:4px;background:#f8fafc;border-radius:6px;padding:4px 6px;}',
    '.kw-source-icon{flex-shrink:0;margin-top:1px;}',
    '.kw-source-icon svg{width:11px;height:11px;fill:none;stroke:' + PRIMARY + ';stroke-width:2;stroke-linecap:round;stroke-linejoin:round;}',
    '.kw-typing{display:flex;align-items:center;gap:5px;padding:10px 13px;background:#fff;border:1px solid #f1f5f9;box-shadow:0 1px 4px rgba(0,0,0,.06);border-radius:16px;border-bottom-left-radius:4px;align-self:flex-start;}',
    '.kw-dot{width:7px;height:7px;border-radius:50%;background:' + PRIMARY + ';opacity:.6;animation:kwBounce 1.2s infinite;}',
    '.kw-dot:nth-child(2){animation-delay:.2s}.kw-dot:nth-child(3){animation-delay:.4s}',
    '@keyframes kwBounce{0%,80%,100%{transform:scaleY(1)}40%{transform:scaleY(1.5)}}',
    '.kw-empty{flex:1;display:flex;flex-direction:column;align-items:center;justify-content:center;text-align:center;padding:24px;color:#94a3b8;font-size:13px;}',
    '.kw-empty-icon{width:40px;height:40px;border-radius:12px;background:#eff6ff;display:flex;align-items:center;justify-content:center;margin-bottom:10px;}',
    '.kw-empty-icon svg{width:20px;height:20px;fill:none;stroke:' + PRIMARY + ';stroke-width:1.8;stroke-linecap:round;stroke-linejoin:round;}',
    '.kw-error{margin:0 4px;padding:8px 12px;background:#fef2f2;border:1px solid #fee2e2;border-radius:10px;font-size:12px;color:#dc2626;}',
    '#kw-input-bar{display:flex;align-items:flex-end;gap:8px;padding:10px 12px;border-top:1px solid #f1f5f9;background:#fff;flex-shrink:0;}',
    '#kw-input{flex:1;border:1px solid #e2e8f0;border-radius:12px;background:#f8fafc;padding:9px 12px;font-size:13px;font-family:inherit;resize:none;min-height:40px;max-height:110px;outline:none;color:#1f2937;transition:border .15s;}',
    '#kw-input:focus{border-color:' + PRIMARY + ';background:#fff;}',
    '#kw-send{flex-shrink:0;width:38px;height:38px;border-radius:11px;background:' + PRIMARY + ';color:#fff;border:none;cursor:pointer;display:flex;align-items:center;justify-content:center;transition:background .15s,opacity .15s;}',
    '#kw-send:hover{filter:brightness(1.1);}',
    '#kw-send:disabled{opacity:.4;cursor:not-allowed;}',
    '#kw-send svg{width:15px;height:15px;fill:none;stroke:#fff;stroke-width:2;stroke-linecap:round;stroke-linejoin:round;}',
  ].join('');
  document.head.appendChild(style);

  /* ── SVG helpers ── */
  function svg(paths, extra) {
    return '<svg viewBox="0 0 24 24" ' + (extra || '') + '>' + paths + '</svg>';
  }
  var ICON_CHAT   = svg('<path d="M21 15a2 2 0 0 1-2 2H7l-4 4V5a2 2 0 0 1 2-2h14a2 2 0 0 1 2 2z"/>');
  var ICON_X      = svg('<line x1="18" y1="6" x2="6" y2="18"/><line x1="6" y1="6" x2="18" y2="18"/>');
  var ICON_TRASH  = svg('<polyline points="3 6 5 6 21 6"/><path d="M19 6l-1 14a2 2 0 0 1-2 2H8a2 2 0 0 1-2-2L5 6"/><path d="M10 11v6"/><path d="M14 11v6"/><path d="M9 6V4h6v2"/>');
  var ICON_SEND   = svg('<line x1="22" y1="2" x2="11" y2="13"/><polygon points="22 2 15 22 11 13 2 9 22 2"/>');
  var ICON_BOOK   = svg('<path d="M4 19.5A2.5 2.5 0 0 1 6.5 17H20"/><path d="M6.5 2H20v20H6.5A2.5 2.5 0 0 1 4 19.5v-15A2.5 2.5 0 0 1 6.5 2z"/>');
  var ICON_FILE   = svg('<path d="M14 2H6a2 2 0 0 0-2 2v16a2 2 0 0 0 2 2h12a2 2 0 0 0 2-2V8z"/><polyline points="14 2 14 8 20 8"/>');

  /* ── DOM ── */
  var badge = document.createElement('button');
  badge.id = 'kw-badge';
  badge.setAttribute('aria-label', 'Open chat');
  badge.innerHTML = ICON_CHAT;
  document.body.appendChild(badge);

  var win = null;
  var msgList = null;
  var inputEl = null;
  var sendBtn = null;
  var isOpen = false;
  var isLoading = false;

  function buildWindow() {
    win = document.createElement('div');
    win.id = 'kw-window';
    win.innerHTML = [
      '<div id="kw-header">',
      '  <div>',
      '    <div id="kw-header-title">' + escHtml(TITLE) + '</div>',
      '    <div id="kw-header-sub">Powered by RAG</div>',
      '  </div>',
      '  <div id="kw-header-actions">',
      '    <button class="kw-icon-btn" id="kw-clear-btn" title="Clear chat">' + ICON_TRASH + '</button>',
      '    <button class="kw-icon-btn" id="kw-close-btn" title="Close">' + ICON_X + '</button>',
      '  </div>',
      '</div>',
      '<div id="kw-messages">',
      '  <div class="kw-empty" id="kw-empty">',
      '    <div class="kw-empty-icon">' + ICON_BOOK + '</div>',
      '    <strong style="color:#374151;font-size:13px">Ask me anything</strong>',
      '    <span style="margin-top:4px;font-size:12px">I\'ll search the knowledge base and answer from your documents.</span>',
      '  </div>',
      '</div>',
      '<div id="kw-input-bar">',
      '  <textarea id="kw-input" rows="1" placeholder="Ask a question..."></textarea>',
      '  <button id="kw-send" disabled aria-label="Send">' + ICON_SEND + '</button>',
      '</div>',
    ].join('');
    document.body.appendChild(win);

    msgList = win.querySelector('#kw-messages');
    inputEl = win.querySelector('#kw-input');
    sendBtn = win.querySelector('#kw-send');

    win.querySelector('#kw-close-btn').addEventListener('click', closeWidget);
    win.querySelector('#kw-clear-btn').addEventListener('click', clearChat);
    sendBtn.addEventListener('click', handleSend);
    inputEl.addEventListener('input', onInput);
    inputEl.addEventListener('keydown', function (e) {
      if (e.key === 'Enter' && !e.shiftKey) { e.preventDefault(); handleSend(); }
    });
  }

  function escHtml(s) {
    return String(s).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/\"/g,'&quot;');
  }

  function onInput() {
    inputEl.style.height = 'auto';
    inputEl.style.height = Math.min(inputEl.scrollHeight, 110) + 'px';
    sendBtn.disabled = !inputEl.value.trim() || isLoading;
  }

  function appendMessage(role, content, sources) {
    var empty = win.querySelector('#kw-empty');
    if (empty) empty.remove();

    var div = document.createElement('div');
    div.className = 'kw-msg kw-msg-' + role;

    var p = document.createElement('p');
    p.style.margin = '0';
    p.textContent = content;
    div.appendChild(p);

    if (role === 'assistant' && sources && sources.length) {
      var srcDiv = document.createElement('div');
      srcDiv.className = 'kw-sources';
      srcDiv.innerHTML = '<strong style="font-size:10px;text-transform:uppercase;letter-spacing:.05em;color:#9ca3af">Sources</strong>';
      sources.forEach(function (s) {
        var item = document.createElement('div');
        item.className = 'kw-source-item';
        item.innerHTML = '<span class="kw-source-icon">' + ICON_FILE + '</span>' +
          '<span><strong style="color:#374151">' + escHtml(s.document_name) + '</strong>' +
          ' — chunk ' + s.chunk_index +
          ' (' + Math.round(s.score * 100) + '% match)</span>';
        srcDiv.appendChild(item);
      });
      div.appendChild(srcDiv);
    }

    msgList.appendChild(div);
    msgList.scrollTop = msgList.scrollHeight;
  }

  function appendTyping() {
    var div = document.createElement('div');
    div.className = 'kw-typing';
    div.id = 'kw-typing';
    div.innerHTML = '<div class="kw-dot"></div><div class="kw-dot"></div><div class="kw-dot"></div>';
    msgList.appendChild(div);
    msgList.scrollTop = msgList.scrollHeight;
  }

  function removeTyping() {
    var t = win.querySelector('#kw-typing');
    if (t) t.remove();
  }

  function appendError(msg) {
    var div = document.createElement('div');
    div.className = 'kw-error';
    div.textContent = msg;
    msgList.appendChild(div);
    msgList.scrollTop = msgList.scrollHeight;
  }

  function handleSend() {
    var query = inputEl.value.trim();
    if (!query || isLoading) return;
    inputEl.value = '';
    inputEl.style.height = 'auto';
    sendBtn.disabled = true;
    appendMessage('user', query);
    appendTyping();
    isLoading = true;

    fetch(API_URL + '/api/v1/chat', {
      method: 'POST',
      headers: { 'Content-Type': 'application/json' },
      body: JSON.stringify({ query: query, session_id: sessionId }),
    })
      .then(function (res) {
        if (!res.ok) return res.json().then(function (d) { throw new Error(d.detail || 'API error ' + res.status); });
        return res.json();
      })
      .then(function (data) {
        if (data.session_id && data.session_id !== sessionId) {
          sessionId = data.session_id;
          sessionStorage.setItem('kw_session_id', sessionId);
        }
        removeTyping();
        appendMessage('assistant', data.answer, data.sources);
      })
      .catch(function (err) {
        removeTyping();
        appendError(err.message || 'Something went wrong. Please try again.');
      })
      .finally(function () {
        isLoading = false;
        sendBtn.disabled = !inputEl.value.trim();
      });
  }

  function clearChat() {
    if (msgList) {
      msgList.innerHTML = '<div class="kw-empty" id="kw-empty"><div class="kw-empty-icon">' + ICON_BOOK + '</div><strong style="color:#374151;font-size:13px">Ask me anything</strong><span style="margin-top:4px;font-size:12px">I\'ll search the knowledge base and answer from your documents.</span></div>';
    }
    sessionId = null;
    sessionStorage.removeItem('kw_session_id');
  }

  function openWidget() {
    if (!win) buildWindow();
    win.style.display = 'flex';
    isOpen = true;
    badge.innerHTML = ICON_X;
    badge.setAttribute('aria-label', 'Close chat');
    setTimeout(function () { if (inputEl) inputEl.focus(); }, 100);
  }

  function closeWidget() {
    if (win) win.style.display = 'none';
    isOpen = false;
    badge.innerHTML = ICON_CHAT;
    badge.setAttribute('aria-label', 'Open chat');
  }

  badge.addEventListener('click', function () {
    if (isOpen) closeWidget(); else openWidget();
  });

})();
