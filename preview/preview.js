/* Local preview only: image assets are never edited by this page. */
(() => {
  'use strict';
  const $ = id => document.getElementById(id);
  const key = icon => icon.category + '/' + icon.source.split('/').pop();
  const stem = icon => icon.source.split('/').pop().replace(/\.png$/, '');
  const groups = {view:'界面与操作',frame:'圆框与方框',chart:'图表与指标',file:'文件与书本',media:'播放与媒体',edit:'文字与编辑',user:'人物与联系',sys:'系统与模块',net:'网络与安全',doc:'文档',sheet:'表格',slide:'演示',image:'图片',audio:'音频',video:'视频',live:'流媒体与链接',pack:'压缩与镜像',code:'代码与配置',data:'数据库',app:'程序与系统',other:'通用文件'};
  const toolGroupOrder = new Map(['view','edit','frame','file','media','chart','user','net','sys'].map((group, index) => [group, index]));
  const seriesGroups = {
    playback:['media-play-start.png','media-play-pause.png','media-play-stop.png'],
    folders:['file-folder.png','file-folder-open.png','file-folder-plus.png','file-folder-favorite.png','file-folder-move.png','file-folder-settings.png'],
    transfer:['media-task-upload.png','media-task-upload-all.png','media-task-download.png','media-task-download-all.png'],
    lists:['view-list.png','view-list-bullet.png','view-list-ordered.png','view-list-circle.png','view-list-circle-two.png','view-list-square.png','view-list-square-two.png','view-list-batch.png','view-list-expand.png','view-list-collapse.png'],
    layers:['file-layer-stack.png','file-layer-single.png']
  };
  const defaults = {category:'tools',group:'',search:'',size:24,compareSize:384,mode:'png',compareMode:'png',compareGuides:false,background:'white',guides:false,collapsed:true,compareOpen:true,sidebarCollapsed:false,toolbarOnly:false,selected:['tools/user-avatar.png','tools/user-avatar-contact.png','tools/user-avatar-group.png']};
  let saved = {};
  try { saved = JSON.parse(localStorage.getItem('icon-preview-v1') || '{}'); } catch (_) { /* Private browsing may disable storage. */ }
  const state = {...defaults,...saved};
  if (saved.compareSizeVersion !== 2) { state.compareSize = 384; state.compareSizeVersion = 2; }
  if (!Array.isArray(state.selected)) state.selected = defaults.selected;
  if (typeof state.search !== 'string') state.search = '';
  if (!['','tools','files'].includes(state.category)) state.category = 'tools';
  if (typeof state.group !== 'string') state.group = '';
  if (['list', 'layout', 'arrow'].includes(state.group)) state.group = 'view';
  if (state.group === 'security') state.group = 'net';
  if (!['white','gray','dark','checker'].includes(state.background)) state.background = 'white';
  if (![24,30,36,48,384].includes(Number(state.size))) state.size = 24;
  if (![24,30,36,48,384].includes(Number(state.compareSize))) state.compareSize = 48;
  if (!['png','svg'].includes(state.mode)) state.mode = 'png';
  if (!['png','svg'].includes(state.compareMode)) state.compareMode = 'png';
  if (typeof state.compareGuides !== 'boolean') state.compareGuides = false;
  if (typeof state.toolbarOnly !== 'boolean') state.toolbarOnly = false;
  let registry = [...icons], revision = '', uiRevision = '', etag = '', polling = false;
  const oldKeys = new Map(registry.flatMap(icon =>
    [...new Set([icon.legacy_stem, ...(icon.legacy_stems || [])].filter(Boolean))]
      .map(alias => ['tools/'+alias+'.png', key(icon)])));
  state.selected = [...new Set(state.selected.map(id => oldKeys.get(id) || id))]
    .filter(id => registry.some(icon => key(icon) === id));
  let draggedIcon = null;
  const node = (tag, className, text) => { const el = document.createElement(tag); if (className) el.className = className; if (text !== undefined) el.textContent = text; return el; };
  function persist() { try { localStorage.setItem('icon-preview-v1',JSON.stringify(state)); } catch (_) {} }
  function toast(message) { $('toast').textContent = message; clearTimeout(toast.timer); toast.timer = setTimeout(() => $('toast').textContent = '',2500); }
  function imagePath(icon, size, mode=state.mode) {
    const path = mode === 'svg' && icon.vector_source ? icon.vector_source
      : size > 48 ? icon.source : `${size}/${icon.category}/${icon.source.split('/').pop()}`;
    return path + (revision ? '?v=' + revision : '');
  }
  function canvas(icon, size, zoom=false, comparison=false) {
    const box = node('span','icon-canvas');
    const displaySize = zoom ? Math.min(Number(state.compareSize),120) : size;
    const imageSize = zoom ? Number(state.compareSize) : displaySize;
    box.style.width = box.style.height = displaySize + 'px';
    const img = node('img'); img.src = imagePath(icon,size,zoom || comparison ? state.compareMode : state.mode); img.width = img.height = imageSize; img.alt = stem(icon); img.draggable = false;
    img.addEventListener('error',() => { img.title = '该资源尚未导出或正在保存'; });
    box.append(img); return box;
  }
  function toggle(icon) {
    const id = key(icon), index = state.selected.indexOf(id);
    if (index >= 0) state.selected.splice(index,1);
    else state.selected.push(id);
    persist(); render();
  }
  function reorder(id, targetIndex) {
    const from = state.selected.indexOf(id);
    if (from < 0 || targetIndex < 0 || targetIndex >= state.selected.length || from === targetIndex) return;
    state.selected.splice(from,1);
    state.selected.splice(targetIndex,0,id);
    persist(); comparison();
    const moved = [...$('comparison-grid').children].find(card => card.dataset.icon === id);
    moved?.focus({preventScroll:true});
    toast('已调整顺序');
  }
  function navigation() {
    const groupGlyphs = {view:'menu',edit:'pencil-frame',frame:'square-plus',chart:'bar',file:'folder',media:'play-start',user:'avatar-group',net:'globe',sys:'settings',doc:'doc-guide',sheet:'columns',slide:'monitor',image:'image',audio:'music',video:'camera-video',live:'browser',pack:'archive',code:'code',data:'database',app:'extension',other:'doc'};
    const addGlyph = (button,name) => {
      const icon = registry.find(item => item.category === 'tools' && item.name === name);
      if (!icon) return;
      const image = node('img','nav-glyph');
      image.src = `24/tools/${icon.source.split('/').pop()}`;
      image.alt = ''; image.setAttribute('aria-hidden','true');
      button.append(image);
    };
    $('categories').replaceChildren();
    for (const [value,label,glyph] of [['','全部图标','grid'],['tools','工具图标','tools-open'],['files','文件类型','attach']]) {
      const b = node('button','nav-button' + (state.category === value ? ' active' : ''));
      addGlyph(b,glyph); b.append(node('span','nav-label',label));
      b.append(node('small','',registry.filter(i => !value || i.category === value).length));
      b.onclick = () => {state.category = value; state.group = ''; persist(); render();}; $('categories').append(b);
    }
    const entries = registry.filter(i => !state.category || i.category === state.category);
    const prefixes = [...new Set(entries.map(i => i.group))].sort((a, b) =>
      (toolGroupOrder.get(a) ?? 99) - (toolGroupOrder.get(b) ?? 99) || a.localeCompare(b));
    if (state.group && !prefixes.includes(state.group)) state.group = '';
    $('groups').replaceChildren();
    for (const value of ['',...prefixes]) {
      const label = value ? groups[value] || value : '全部分组';
      const b = node('button','nav-button' + (state.group === value ? ' active' : ''));
      if (value) addGlyph(b,groupGlyphs[value]); else addGlyph(b,'org-chart');
      b.append(node('span','nav-label',label));
      b.append(node('small','',entries.filter(i => !value || i.group === value).length));
      b.onclick = () => {state.group = value; persist(); render();}; $('groups').append(b);
    }
    const workspace = $('compare-nav');
    if (!workspace.querySelector('.nav-glyph')) addGlyph(workspace,'split'),workspace.insertBefore(workspace.querySelector('.nav-glyph'),workspace.firstChild);
  }
  function comparison() {
    const chosen = state.selected.map(id => registry.find(i => key(i) === id)).filter(Boolean);
    const compareSize = Number(state.compareSize);
    $('compare').style.setProperty('--compare-size',compareSize+'px');
    $('compare-count').textContent = chosen.length + ' 个';
    $('compare-nav-count').textContent = chosen.length;
    $('compare-nav').classList.toggle('active',state.compareOpen);
    $('compare-nav').setAttribute('aria-pressed',String(state.compareOpen));
    $('compare').classList.toggle('hidden',!state.compareOpen);
    document.body.classList.toggle('compare-hidden',!state.compareOpen);
    $('compare').classList.toggle('collapsed',state.collapsed);
    $('collapse').textContent = state.collapsed ? '展开对比' : '收起';
    $('collapse').setAttribute('aria-expanded',String(!state.collapsed));
    const area = $('comparison-grid'); area.replaceChildren();
    if (!chosen.length) area.append(node('div','empty-comparison','点击下方图标，加入并排对比。'));
    for (const icon of chosen) {
      const card = node('article','comparison-card');
      const id = key(icon), index = state.selected.indexOf(id);
      card.dataset.icon = id; card.tabIndex = -1;
      const title = node('div','comparison-name');
      const handle = node('span','drag-handle','⠿'); handle.draggable = true; handle.title = '拖动调整顺序'; handle.setAttribute('aria-hidden','true');
      handle.ondragstart = event => {draggedIcon = id; event.dataTransfer.effectAllowed = 'move'; event.dataTransfer.setData('text/plain',id); card.classList.add('dragging');};
      handle.ondragend = () => {draggedIcon = null; for (const el of $('compare').querySelectorAll('.dragging,.drag-over')) el.classList.remove('dragging','drag-over');};
      card.ondragover = event => {if (draggedIcon && draggedIcon !== id) {event.preventDefault(); event.dataTransfer.dropEffect = 'move'; card.classList.add('drag-over');}};
      card.ondragleave = event => {if (!card.contains(event.relatedTarget)) card.classList.remove('drag-over');};
      card.ondrop = event => {event.preventDefault(); const source = draggedIcon; draggedIcon = null; if (source && source !== id) reorder(source,state.selected.indexOf(id));};
      const actions = node('span','card-order');
      for (const [offset,label,symbol] of [[-1,'前移','‹'],[1,'后移','›']]) {
        const button = node('button','order-button',symbol); button.type = 'button'; button.title = label; button.setAttribute('aria-label',label+' '+stem(icon));
        button.disabled = index+offset < 0 || index+offset >= state.selected.length;
        button.onclick = () => reorder(id,index+offset); actions.append(button);
      }
      const remove = node('button','remove','×'); remove.title = '移除 ' + stem(icon); remove.setAttribute('aria-label',remove.title); remove.onclick = () => toggle(icon); actions.append(remove);
      title.append(handle,node('span','comparison-stem',stem(icon)),actions);
      card.append(title);
      const zoom = node('div','zoom-art preview-surface'); zoom.append(canvas(icon,compareSize,true)); card.append(zoom);
      const dimensions = node('div','preview-caption','正在测量图形尺寸…');
      const size = icon.graphic_size;
      dimensions.textContent = size ? `可见图形 ${size[0].toFixed(1)} × ${size[1].toFixed(1)} px（24px画布）` : '图形尺寸不可用';
      card.append(dimensions);
      const row = node('div','native-row');
      for (const size of [24,30,36,48]) {
        const sample = node('div','native-sample'), art = node('div','native-art preview-surface'); art.append(canvas(icon,size,false,true)); sample.append(art,node('small','',size + 'px')); row.append(sample);
      }
      card.append(row);
      const links = node('div');
      for (const [label,path] of [['源 PNG',icon.source],['SVG',icon.vector_source]]) {
        if (!path) continue;
        const a = node('a','source-link',label); a.href = path + (revision ? '?v=' + revision : ''); a.target = '_blank'; a.rel = 'noopener'; links.append(a);
      }
      card.append(links); area.append(card);
    }
    $('toolbar-strips').replaceChildren();
    const strip = node('div','toolbar-strip preview-surface');
    for (const icon of chosen) {
      const button = node('div','toolbar-button'), id = key(icon);
      button.title = stem(icon)+' · 拖动或左右键调整顺序 · Delete移除'; button.dataset.icon = id; button.draggable = true;
      button.tabIndex = 0; button.setAttribute('role','button'); button.setAttribute('aria-label',button.title);
      button.onkeydown = event => {
        if (event.key === 'ArrowLeft' || event.key === 'ArrowRight') {
          event.preventDefault(); reorder(id,state.selected.indexOf(id)+(event.key === 'ArrowLeft' ? -1 : 1));
        } else if (event.key === 'Delete') {
          event.preventDefault(); const index = state.selected.indexOf(id); toggle(icon);
          const remaining = $('toolbar-strips').querySelectorAll('.toolbar-button');
          (remaining[Math.min(index,remaining.length-1)] || $('collapse')).focus({preventScroll:true});
        }
      };
      button.ondragstart = event => {draggedIcon = id; event.dataTransfer.effectAllowed = 'move'; event.dataTransfer.setData('text/plain',id); button.classList.add('dragging');};
      button.ondragend = () => {draggedIcon = null; for (const el of $('compare').querySelectorAll('.dragging,.drag-over')) el.classList.remove('dragging','drag-over');};
      button.ondragover = event => {if (draggedIcon && draggedIcon !== id) {event.preventDefault(); event.dataTransfer.dropEffect = 'move'; button.classList.add('drag-over');}};
      button.ondragleave = event => {if (!button.contains(event.relatedTarget)) button.classList.remove('drag-over');};
      button.ondrop = event => {event.preventDefault(); const source = draggedIcon; draggedIcon = null; if (source && source !== id) reorder(source,state.selected.indexOf(id));};
      button.append(canvas(icon,24,false,true)); strip.append(button);
    }
    if (!chosen.length) strip.append(node('span','empty-toolbar','点击下方图标，加入工具栏对比。'));
    $('toolbar-strips').append(strip);
  }
  function render() {
    navigation();
    document.body.classList.toggle('sidebar-collapsed',state.sidebarCollapsed);
    $('sidebar-toggle').textContent = state.sidebarCollapsed ? '›' : '‹';
    const sidebarLabel = state.sidebarCollapsed ? '展开侧栏' : '收起侧栏';
    $('sidebar-toggle').title = sidebarLabel; $('sidebar-toggle').setAttribute('aria-label',sidebarLabel);
    document.body.dataset.bg = state.background;
    $('grid').style.setProperty('--list-size',Number(state.size)+'px');
    document.body.classList.toggle('compare-guides',state.compareGuides);
    $('title').textContent = state.group ? groups[state.group] || state.group : state.category === 'tools' ? '工具图标' : state.category === 'files' ? '文件类型' : '全部图标';
    const tokens = state.search.toLowerCase().trim().split(/\s+/).filter(Boolean);
    const visible = registry.filter(i => (!state.category || i.category === state.category) && (!state.group || i.group === state.group)
      && tokens.every(token => `${stem(i)} ${i.name} ${i.label} ${(i.keywords || []).join(' ')} ${i.legacy_stem || ''} ${(i.legacy_stems || []).join(' ')} ${i.legacy_name || ''} ${groups[i.group] || ''}`.toLowerCase().includes(token)));
    $('count').textContent = visible.length + ' / ' + registry.length;
    $('mode-hint').textContent = state.mode === 'png'
      ? '列表与对比均可选择 24/30/36/48px 对应 PNG，或 384px 原图。'
      : 'SVG：按所选尺寸预览矢量源；没有 SVG 的图标使用对应尺寸 PNG，选择原图时使用 384px PNG。';
    const grid = $('grid'); grid.replaceChildren();
    if (!visible.length) grid.append(node('p','empty','没有匹配图标，试试其他名称或分组。'));
    for (const icon of visible) {
      const selected = state.selected.includes(key(icon)), card = node('article','card' + (selected ? ' selected' : ''));
      const select = node('button','card-select'); select.type = 'button';
      select.setAttribute('aria-pressed',String(selected));
      select.title = (selected ? '移出对比：' : '加入对比：') + stem(icon);
      select.setAttribute('aria-label',select.title);
      select.append(node('span','select-indicator','✓'));
      const art = node('div','art preview-surface'), box = canvas(icon,Number(state.size)); box.querySelector('img').loading = 'lazy'; art.append(box);
      select.append(art); select.onclick = () => toggle(icon);
      const name = node('span','card-name',stem(icon)); name.title = '选中文字后按 Ctrl+C 复制名称';
      card.append(select,name,node('span','card-label',icon.label + (state.mode === 'svg' && !icon.vector_source ? ' · PNG' : '') + (Number(state.size)>48 && !(state.mode === 'svg' && icon.vector_source) ? ' · 原图' : '')));
      grid.append(card);
    }
    comparison();
  }
  for (const id of ['size','background']) {
    const el = $(id); if (el.type === 'checkbox') el.checked = Boolean(state[id]); else el.value = state[id];
    el.addEventListener('change',() => {state[id] = el.type === 'checkbox' ? el.checked : el.value; persist(); render();});
  }
  $('compare-size').value = state.compareSize;
  $('compare-mode').value = state.compareMode;
  $('compare-mode').onchange = event => {state.compareMode = event.target.value; persist(); comparison();};
  $('compare-guides').checked = state.compareGuides;
  $('compare-guides').onchange = event => {
    state.compareGuides = event.target.checked;
    document.body.classList.toggle('compare-guides',state.compareGuides);
    persist(); comparison();
  };
  $('compare-size').onchange = event => {state.compareSize = Number(event.target.value); state.collapsed = false; persist(); comparison();};
  $('search').value = state.search;
  $('search').oninput = event => {state.search = event.target.value; persist(); render();};
  $('clear').onclick = () => {state.selected = []; persist(); render();};
  $('compare-nav').onclick = () => {state.compareOpen = !state.compareOpen; persist(); comparison();};
  $('sidebar-toggle').onclick = () => {
    state.sidebarCollapsed = !state.sidebarCollapsed;
    document.body.classList.toggle('sidebar-collapsed',state.sidebarCollapsed);
    $('sidebar-toggle').textContent = state.sidebarCollapsed ? '›' : '‹';
    const label = state.sidebarCollapsed ? '展开侧栏' : '收起侧栏';
    $('sidebar-toggle').title = label; $('sidebar-toggle').setAttribute('aria-label',label); persist();
  };
  $('series-group').onchange = event => {
    const selectedSeries = event.target.value;
    const series = selectedSeries === 'people' ? defaults.selected.map(path => path.split('/').pop()) : seriesGroups[selectedSeries];
    if (!series) return;
    const wanted = new Set(series);
    state.category = 'tools'; state.group = ''; state.search = ''; $('search').value = '';
    state.selected = registry.filter(icon => icon.category === 'tools' && wanted.has(icon.source.split('/').pop())).map(key);
    state.collapsed = false; state.compareOpen = true; persist(); render();
    toast('已加入系列组 · ' + state.selected.length + ' 个图标');
    event.target.value = '';
  };
  $('collapse').onclick = () => {state.collapsed = !state.collapsed; persist(); comparison();};
  function status(text,kind) { $('live').textContent = text; $('live').dataset.state = kind; }
  async function refresh(manual=false) {
    if (polling || draggedIcon) return;
    if (location.protocol === 'file:') {status('离线预览 · 双击 preview.cmd 开启实时刷新','offline'); if (manual) {revision = String(Date.now()); render();} return;}
    polling = true;
    try {
      const response = await fetch('/api/state',{cache:'no-store',headers:etag && !manual ? {'If-None-Match':etag} : {}});
      if (response.status === 304) {status('实时预览已连接 · 约 1.5 秒检查','live'); return;}
      if (!response.ok) throw new Error('Preview server unavailable');
      const next = await response.json();
      if (!Array.isArray(next.icons) || typeof next.revision !== 'string') throw new Error('Invalid preview state');
      etag = response.headers.get('ETag') || '';
      if (uiRevision && uiRevision !== next.uiRevision) {persist(); location.reload(); return;}
      uiRevision = next.uiRevision;
      if (revision !== next.revision || manual) {
        const changed = Boolean(revision); revision = next.revision; registry = next.icons;
        state.selected = state.selected.filter(id => registry.some(i => key(i) === id));
        render(); if (changed) toast('图标已更新 · ' + new Date().toLocaleTimeString());
      }
      status('实时预览已连接 · 约 1.5 秒检查','live');
    } catch (_) { status('自动刷新未连接 · 请运行 preview.cmd','error'); }
    finally {polling = false;}
  }
  $('refresh').onclick = () => refresh(true);
  window.iconPreview = {render};
  render(); refresh(); setInterval(() => {if (!document.hidden) refresh();},1500);
  document.addEventListener('visibilitychange',() => {if (!document.hidden) refresh();});
})();
