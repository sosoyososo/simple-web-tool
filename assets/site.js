(function () {
  'use strict';

  var state = { query: '', category: '', tag: '' };

  var icons = {
    chart: '<svg viewBox="0 0 24 24"><path d="M4 20V4M4 20h16M8 16l4-5 3 2 5-7"/></svg>',
    bars: '<svg viewBox="0 0 24 24"><path d="M5 20V10M10 20V4M15 20v-7M20 20v-4"/></svg>',
    tool: '<svg viewBox="0 0 24 24"><path d="M14 6a4 4 0 00-5 5l-6 6 2 2 6-6a4 4 0 005-5l-3 3-3-3z"/></svg>'
  };

  function el(tag, cls, text) {
    var node = document.createElement(tag);
    if (cls) node.className = cls;
    if (text != null) node.textContent = text;
    return node;
  }

  function normalize(s) {
    return (s || '').toLowerCase().trim();
  }

  function load(url, done) {
    var xhr = new XMLHttpRequest();
    xhr.open('GET', url, true);
    xhr.onreadystatechange = function () {
      if (xhr.readyState !== 4) return;
      if (xhr.status === 200 || xhr.status === 0) {
        try { done(JSON.parse(xhr.responseText)); }
        catch (e) { done([]); }
      } else {
        done([]);
      }
    };
    xhr.send(null);
  }

  function renderChips(container, values, key, allLabel) {
    container.innerHTML = '';
    var all = el('button', 'chip' + (!state[key] ? ' active' : ''), allLabel);
    all.type = 'button';
    all.addEventListener('click', function () { state[key] = ''; update(); });
    container.appendChild(all);
    values.forEach(function (value) {
      var chip = el('button', 'chip' + (state[key] === value ? ' active' : ''), value);
      chip.type = 'button';
      chip.addEventListener('click', function () {
        state[key] = state[key] === value ? '' : value;
        update();
      });
      container.appendChild(chip);
    });
  }

  function buildCard(tool) {
    var card = el('a', 'card');
    card.href = tool.url;
    card.setAttribute('aria-label', '打开 ' + tool.name);

    var head = el('div', 'card-head');
    var icon = el('div', 'card-icon');
    icon.innerHTML = icons[tool.icon] || icons.tool;
    var titleWrap = el('div', 'card-title');
    titleWrap.appendChild(el('h3', null, tool.name));
    if (tool.badge) titleWrap.appendChild(el('span', 'badge', tool.badge));
    head.appendChild(icon);
    head.appendChild(titleWrap);
    card.appendChild(head);

    card.appendChild(el('p', 'card-desc', tool.description));

    var meta = el('div', 'card-meta');
    var left = el('div');
    var tags = el('div', 'card-tags');
    (tool.tags || []).forEach(function (tag) { tags.appendChild(el('span', 'tag', tag)); });
    left.appendChild(tags);
    left.appendChild(el('div', 'category', tool.category || ''));
    meta.appendChild(left);
    meta.appendChild(el('span', 'open', '打开 →'));
    card.appendChild(meta);

    return card;
  }

  function matches(tool) {
    if (state.category && tool.category !== state.category) return false;
    if (state.tag && (tool.tags || []).indexOf(state.tag) === -1) return false;
    if (state.query) {
      var hay = normalize([tool.name, tool.description, tool.category, (tool.tags || []).join(' ')].join(' '));
      var words = normalize(state.query).split(/\s+/).filter(Boolean);
      for (var i = 0; i < words.length; i++) {
        if (hay.indexOf(words[i]) === -1) return false;
      }
    }
    return true;
  }

  function update() {
    var tools = window.__tools || [];
    var shown = tools.filter(matches);
    var grid = document.getElementById('grid');
    grid.innerHTML = '';
    shown.forEach(function (tool) { grid.appendChild(buildCard(tool)); });

    document.getElementById('count').textContent =
      '共 ' + shown.length + ' 个工具' + (shown.length !== tools.length ? '（已筛选）' : '');
    document.getElementById('empty').hidden = shown.length !== 0;
    var hasFilter = !!(state.query || state.category || state.tag);
    document.getElementById('clear').hidden = !hasFilter;

    renderChips(document.getElementById('categories'),
      tools.map(function (t) { return t.category; }).filter(function (v, i, a) { return v && a.indexOf(v) === i; }),
      'category', '全部分类');
    var allTags = [];
    tools.forEach(function (t) {
      (t.tags || []).forEach(function (tag) { if (allTags.indexOf(tag) === -1) allTags.push(tag); });
    });
    renderChips(document.getElementById('tags'), allTags, 'tag', '全部标签');
  }

  function clearFilters() {
    state.query = ''; state.category = ''; state.tag = '';
    document.getElementById('search').value = '';
    update();
  }

  document.getElementById('search').addEventListener('input', function (e) {
    state.query = e.target.value;
    update();
  });
  document.getElementById('clear').addEventListener('click', clearFilters);
  document.getElementById('emptyClear').addEventListener('click', clearFilters);

  load('tools.json', function (tools) {
    window.__tools = Array.isArray(tools) ? tools : [];
    if (!window.__tools.length) {
      document.getElementById('empty').hidden = false;
      document.getElementById('empty').querySelector('p').textContent =
        '无法加载 tools.json。请通过本地 HTTP 服务打开本页（例如 python3 -m http.server）。';
      document.getElementById('emptyClear').hidden = true;
    }
    update();
  });
})();
