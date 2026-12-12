/* Field, shop, rewards and local save. Images are separate, locally drawn SVGs. */
(() => {
  'use strict';
  const { crops, cropIds, outfits, talents, talentIds } = Farm;
  const $ = id => document.getElementById(id);
  const fmt = n => n.toLocaleString('en-US');
  const artwork = (folder, id) => window.farmArtwork?.[`${folder}/${id}`] ?? `assets/${folder}/${id}.svg`;
  const picture = (folder, id, cls = '') => `<img class="${cls}" src="${artwork(folder, id)}" alt="">`;
  const icon = (id, cls) => picture('icons', id, cls);
  const fruit = id => picture('crops', id);
  const actor = id => picture('actors', id);
  const priceTag = n => `${icon('coin', 'tiny')}${fmt(n)}`;
  const time = secs => secs >= 60 ? `${Math.floor(secs / 60)}:${String(secs % 60).padStart(2, '0')}` : `${secs}秒`;
  const panel = $('panel');
  const indices = Array.from({ length: 12 }, (_, i) => i);
  const SAVE_KEY = 'xiaoman.farm.1';
  let state, saveFailed = false, active = '', quantity = 1, shopId;
  const clock = Farm.playClock();
  try { state = Farm.restore(localStorage.getItem(SAVE_KEY)); } catch { saveFailed = true; }
  state ??= Farm.newFarm();
  let audio;
  function play(event = 'tap') {
    if (!state.sound || !window.AudioContext || document.hidden) return;
    try {
      audio ??= new AudioContext();
      if (audio.state === 'suspended') audio.resume().catch(() => {});
      const notes = { sow: [360, 540], coin: [783, 1047, 1319], level: [523, 659, 784, 1047], tap: [620], wear: [587, 879, 988] };
      notes[event].forEach((freq, i) => {
        const t = audio.currentTime + i * .073;
        const osc = audio.createOscillator(), gain = audio.createGain();
        osc.type = event === 'sow' ? 'triangle' : 'sine';
        osc.frequency.setValueAtTime(freq, t);
        gain.gain.setValueAtTime(.001, t);
        gain.gain.exponentialRampToValueAtTime(.09, t + .009);
        gain.gain.exponentialRampToValueAtTime(.001, t + .18);
        osc.connect(gain).connect(audio.destination);
        osc.start(t);
        osc.stop(t + .19);
      });
    } catch { /* Sound is optional on browsers without audio output. */ }
  }

  let toastTimer;
  function toast(html, duration = 2250) {
    const node = $('message');
    clearTimeout(toastTimer);
    if (panel.open) panel.append(node);
    else $('game').append(node);
    node.innerHTML = html;
    node.classList.add('visible');
    toastTimer = setTimeout(() => node.classList.remove('visible'), duration);
  }
  function save() {
    try {
      localStorage.setItem(SAVE_KEY, JSON.stringify(state));
      saveFailed = false;
    } catch {
      if (!saveFailed) toast('浏览器未允许存档，进度仅在本次游戏保留', 4000);
      saveFailed = true;
    }
  }
  function animate(element, cls) {
    element.classList.remove(cls);
    void element.offsetWidth;
    element.classList.add(cls);
  }
  function refresh() {
    if (Farm.rescue(state)) toast('补给到了！送你 1 颗胡萝卜种子');
    save();
    renderHud();
    renderField();
  }

  const plots = indices.map(i => {
    const b = document.createElement('button');
    b.className = 'plot';
    b.dataset.plot = i;
    b.style.setProperty('--delay', `${-i * .49}s`);
    $('field').append(b);
    return b;
  });
  const seeds = cropIds.map(id => {
    const b = document.createElement('button');
    b.className = 'seed';
    b.dataset.seed = id;
    b.innerHTML = `${fruit(id)}<b></b><span class="seed-name">${crops[id].name}</span>`;
    $('seeds').append(b);
    return b;
  });

  function renderHud() {
    $('level').textContent = `Lv.${state.level}`;
    $('coins').textContent = fmt(state.coins);
    $('xp').textContent = `${state.xp} / ${Farm.xpNeeded(state.level)}`;
    $('xp-fill').style.width = `${state.xp / Farm.xpNeeded(state.level) * 100}%`;
    for (const id of ['avatar', 'actor']) {
      const url = artwork('actors', state.outfit);
      if ($(id).getAttribute('src') !== url) $(id).src = url;
    }
    $('sound').setAttribute('aria-pressed', String(state.sound));
    $('sound').title = state.sound ? '关闭音效' : '开启音效';
    $('sound').querySelector('img').src = artwork('icons', state.sound ? 'sound' : 'mute');
    $('new-talent').hidden = !state.pending.length;
    $('new-talent').textContent = state.pending.length;
    for (const b of seeds) {
      const id = b.dataset.seed, n = state.seeds[id];
      b.classList.toggle('sold-out', !n);
      b.setAttribute('aria-pressed', String(state.selected === id));
      b.setAttribute('aria-label', `${crops[id].name}种子，${n} 颗`);
      b.querySelector('b').textContent = `×${n}`;
      b.title = `${crops[id].name} · ${time(crops[id].seconds)} · 售价 ${Farm.unitPrice(state, id)} 金币`;
    }
    const helper = $('helper');
    if (helper) {
      helper.hidden = state.level < 3;
      helper.setAttribute('aria-pressed', String(state.auto));
      helper.textContent = `自动收种 ${state.auto ? '开' : '关'}`;
    }
  }

  function renderField() {
    let count = 0;
    for (const [i, p] of state.plots.entries()) {
      const b = plots[i];
      const pct = p ? 1 - p.left / (1000 * crops[p.id].seconds) : 0;
      const step = !p ? 'empty' : !p.left ? 'ripe' : pct > .34 ? 'young' : 'sprout';
      const key = p ? `${p.id}-${step}` : step;
      if (key !== b.dataset.key) {
        b.dataset.key = key;
        b.dataset.step = step;
        if (!p) b.innerHTML = icon('plus', 'plant-here');
        else {
          const drawing = step === 'sprout' ? 'sprout' : key;
          b.innerHTML = picture('crops', drawing, 'plant') + (p.left === 0 ?
            icon('spark', 'spark s1') + icon('spark', 'spark s2') :
            '<span class="growth"><i></i></span><span class="timer"></span>');
        }
      }
      let label;
      if (!p) label = `种下${crops[state.selected].name}`;
      else if (!p.left) {
        count++;
        label = `收获并出售${crops[p.id].name}`;
      } else {
        const left = time(Math.ceil(p.left / 1000));
        b.querySelector('.growth i').style.width = `${pct * 100}%`;
        const timer = b.querySelector('.timer');
        if (timer.textContent !== left) timer.textContent = left;
        label = `${crops[p.id].name}，还需 ${left}`;
      }
      if (b.title !== label) {
        b.title = label;
        b.setAttribute('aria-label', `菜地 ${i + 1}，${label}`);
      }
    }
    $('ripe-count').hidden = !count;
    $('ripe-count').textContent = count;
  }

  function floatingSale(item) {
    const a = plots[item.index].getBoundingClientRect();
    const token = document.createElement('span');
    token.className = 'gain';
    token.style.left = `${a.left + a.width / 2}px`;
    token.style.top = `${a.top + a.height * .25}px`;
    token.innerHTML = `${icon('coin')}+${fmt(item.coins)}`;
    $('effects').append(token);
    setTimeout(() => token.remove(), 1200);
  }
  function saleMessage(sale) {
    return `<span>售出 ${sale.count} 份</span><strong>${icon('coin')}+${fmt(sale.total)}</strong><strong>${icon('star')}+${sale.xp}</strong>`;
  }
  function onSale(sale, automatic = false) {
    const awarded = state.pending.some(o => o.level > sale.previousLevel);
    refresh();
    if (!automatic) play(awarded ? 'level' : 'coin');
    if (panel.open && automatic) {
      if (active !== 'choice') renderPanel();
      return;
    }
    sale.items.forEach(floatingSale);
    animate($('coins'), 'pop');
    animate($('actor').parentNode, 'hop');
    let msg = saleMessage(sale);
    if (sale.lucky) msg += '<span>幸运翻倍</span>';
    if (sale.gift) msg += '<span>常客回礼</span>';
    if (state.level > sale.previousLevel) msg += `<span>升到 Lv.${state.level}</span>`;
    if (awarded && !automatic) open('choice');
    else toast(msg, automatic ? 1600 : 2200);
  }
  function harvest(which) {
    const sale = Farm.harvest(state, which);
    if (!sale) return toast('还没有成熟的作物，先种点菜吧');
    onSale(sale);
  }
  function sow(which) {
    const id = state.selected;
    if (state.plots.every(Boolean)) return toast('菜地种满啦，收获后再播种吧');
    if (!state.seeds[id]) return open('shop', id);
    const n = Farm.sow(state, which);
    refresh();
    if (!n) return;
    play('sow');
    animate($('actor').parentNode, 'hop');
    toast(`${fruit(id)} 种下 ${n} 颗${crops[id].name} · ${time(crops[id].seconds)}后成熟`, 1600);
  }
  function plotAction(i) {
    const p = state.plots[i];
    if (!p) return sow([i]);
    if (!p.left) return harvest([i]);
    toast(`${fruit(p.id)} ${crops[p.id].name}还有 ${time(Math.ceil(p.left / 1000))} 成熟`);
  }

  const headings = {
    shop: ['shop', '种子商店'], wardrobe: ['wardrobe', '农夫换装'], choice: ['talent', '选择天赋'],
    talents: ['talent', '农场天赋'], profile: ['basket', '农场手记'], settings: ['settings', '游戏设置']
  };
  function shopPage() {
    const rows = cropIds.map(id => {
      const c = crops[id];
      return `<button class="crop-row" data-crop="${id}" aria-pressed="${id === shopId}">
        ${fruit(id)}<span>${c.name}<small>持有 ${state.seeds[id]}</small></span>
        <span>${icon('clock', 'tiny')}${time(c.seconds)}</span>
        <span>售 ${priceTag(Farm.unitPrice(state, id))}</span>
        <span>${icon('star', 'tiny')}+${c.xp}</span>
        <b>${priceTag(c.cost)}</b></button>`;
    }).join('');
    const cost = crops[shopId].cost * quantity;
    return `<div class="intro">收获时自动出售<span class="balance">${priceTag(state.coins)}</span></div>
      <div class="rows">${rows}</div>
      <div class="purchase">
        <div class="quantity"><button data-action="minus" aria-label="减少一颗" ${quantity === 1 ? 'disabled' : ''}>−</button><b>${quantity}</b>
        <button data-action="plus" aria-label="增加一颗" ${quantity === 99 ? 'disabled' : ''}>+</button><button data-action="dozen">12 颗</button></div>
        <button class="cta" data-action="buy" ${state.coins < cost ? 'disabled' : ''}>${state.coins >= cost ? '购买' : '金币不足'} ${priceTag(cost)}</button>
      </div>`;
  }
  function wardrobePage() {
    const cards = Object.entries(outfits).map(([id, o]) => {
      const owned = state.owned.includes(id), current = state.outfit === id;
      return `<div class="outfit ${current ? 'wearing' : ''}">${actor(id)}<h3>${o.name}</h3>
        <button data-wear="${id}" class="cta ${owned ? '' : 'gold'}" ${current || (!owned && state.coins < o.cost) ? 'disabled' : ''}>
        ${current ? '穿戴中' : owned ? '换上' : priceTag(o.cost)}</button></div>`;
    }).join('');
    return `<div class="intro">购买后可随时换装<span class="balance">${priceTag(state.coins)}</span></div><div class="outfits">${cards}</div>`;
  }
  function choicePage() {
    const offer = state.pending[0];
    const cards = offer.ids.map(id => `<button class="choice" data-choose="${id}">
      ${icon(id)}<h3>${talents[id].name}</h3><p>${talents[id].text}</p>
      <b>${state.effects[id] ? `叠加至 ${state.effects[id] + 1} 层` : '选择'}</b></button>`).join('');
    return `<div class="reward">${saleMessage(state.lastSale)}</div>
      <p class="subtitle">恭喜升到 Lv.${offer.level}！选一个永久金币加成</p>
      <div class="choices">${cards}</div><button class="later" data-action="close">稍后在「天赋」中选择</button>`;
  }
  function talentsPage() {
    const rows = talentIds.map(id => `<div class="skill ${state.effects[id] ? 'obtained' : ''}">
      ${icon(id)}<div><h3>${talents[id].name}<small>${state.effects[id] ? `${state.effects[id]} 层` : '未获得'}</small></h3><p>${talents[id].text}</p></div>
    </div>`).join('');
    return `<p class="subtitle">每升 2 级三选一，可重复叠加 · 下次 Lv.${Farm.nextChoice(state.level)}</p>
      ${state.pending.length ? `<button class="cta" data-action="choice">选择天赋（${state.pending.length}）</button>` : ''}
      <div class="skills">${rows}</div>`;
  }
  function profilePage() {
    const sale = state.lastSale;
    const mins = Math.floor(state.played / 60000);
    return `<div class="intro">小满农场 · Lv.${state.level}<span class="balance">${priceTag(state.coins)}</span></div>
      <div class="summary"><span>累计出售<b>${fmt(state.sold)} 份</b></span><span>累计收入<b>${priceTag(state.earned)}</b></span><span>在线耕作<b>${mins} 分 ${Math.floor(state.played / 1000) % 60} 秒</b></span></div>
      <section class="note"><h3>上次收获</h3>${sale ? `<div class="reward">${saleMessage(sale)}</div>
      <p>原价 ${fmt(sale.base)} 金币，天赋额外赚了 ${fmt(sale.total - sale.base)} 金币${sale.lucky ? `，触发 ${sale.lucky} 次幸运草` : ''}${sale.gift ? `，收到 ${sale.gift} 份常客回礼` : ''}。</p>` : '<p>点成熟的作物，或一键收获，作物会自动售出。</p>'}</section>
      <section class="note"><h3>下一个目标</h3><p>再获得 ${Farm.xpNeeded(state.level) - state.xp} 点经验升到 Lv.${state.level + 1}。每升 2 级可以选一次金币天赋。</p>${state.level < 3 ? '<p>Lv.3 解锁自动收种，在线时可以让小农夫帮忙。</p>' : ''}</section>
      <button class="cta" data-action="talents">查看天赋</button>`;
  }
  function settingsPage() {
    return `<section class="note"><h3>怎么玩</h3><p>选中下方的种子，点空地播种。点闪光的作物就会收获并出售，获得金币和经验。金币可以购买种子和新衣服。</p>
      <p>只有农场页面可见时，作物才会生长。切到后台或关闭页面会暂停，回来时接着种。</p></section>
      <section class="note options">
        <div><h3>游戏音效</h3><button class="switch" data-action="sound" aria-pressed="${state.sound}">${state.sound ? '已开启' : '已关闭'}</button></div>
        <div><h3>自动收种</h3><button class="switch" data-action="auto" aria-pressed="${state.auto}" ${state.level < 3 ? 'disabled' : ''}>${state.level < 3 ? 'Lv.3 解锁' : state.auto ? '已开启' : '已关闭'}</button></div>
        <p>小农夫会自动卖出成熟的作物，用库存里的同种种子补种。种子用完时留出空地。</p>
      </section><small class="save-note">${saveFailed ? '浏览器未允许存档，请勿关闭页面' : '进度已自动保存在当前浏览器'}</small>`;
  }
  const pages = { shop: shopPage, wardrobe: wardrobePage, choice: choicePage, talents: talentsPage, profile: profilePage, settings: settingsPage };
  function renderPanel() {
    const focus = document.activeElement;
    const ref = panel.contains(focus) && focus !== panel && focus.dataset ?
      ['action', 'crop', 'wear', 'choose'].find(k => focus.dataset[k]) : null;
    const scroll = panel.querySelector('.inside')?.scrollTop || 0;
    if (panel.contains($('message'))) $('game').append($('message'));
    const [image, title] = headings[active];
    panel.className = `panel ${active}-page`;
    panel.innerHTML = `<div class="ribbon">${icon(image)}<h2 id="panel-title">${title}</h2></div>
      <button class="close" data-action="close" aria-label="关闭">${icon('close')}</button>
      <div class="inside">${pages[active]()}</div>`;
    panel.querySelector('.inside').scrollTop = scroll;
    if (ref) panel.querySelector(`[data-${ref}="${focus.dataset[ref]}"]`)?.focus({ preventScroll: true });
  }
  function open(page, id) {
    $('message').classList.remove('visible');
    if (page === 'shop') { shopId = id || state.selected; quantity = 1; }
    active = page;
    renderPanel();
    if (!panel.open) panel.showModal();
    panel.querySelector('.inside').scrollTop = 0;
  }
  function close() {
    if (panel.contains($('message'))) $('game').append($('message'));
    panel.close();
    active = '';
  }
  function purchase() {
    if (!Farm.buy(state, shopId, quantity)) return;
    refresh();
    play('coin');
    close();
    toast(`${fruit(shopId)} 买到 ${quantity} 颗${crops[shopId].name}种子，已选中`);
  }
  function dress(id) {
    if (!Farm.wear(state, id)) return;
    refresh();
    close();
    play('wear');
    animate($('actor').parentNode, 'hop');
    toast(`换上了「${outfits[id].name}」`);
  }
  function pick(id) {
    if (!Farm.choose(state, id)) return;
    refresh();
    play('level');
    if (state.pending.length) return open('choice');
    close();
    toast(`${icon(id)} 获得天赋 · ${talents[id].name} ×${state.effects[id]}`);
  }
  function select(id) {
    if (!state.seeds[id]) return open('shop', id);
    state.selected = id;
    play();
    refresh();
    toast(`${fruit(id)} ${crops[id].name} · ${time(crops[id].seconds)} · 售 ${priceTag(Farm.unitPrice(state, id))}`, 1400);
  }
  function toggle(key) {
    if (key === 'auto' && state.level < 3) return;
    state[key] = !state[key];
    play();
    refresh();
    if (active) renderPanel();
    else if (key === 'auto') toast(state.auto ? '开始自动收获并用同种种子补种' : '已停止自动收种');
  }
  function changeQty(n) {
    quantity = Math.min(99, Math.max(1, n));
    renderPanel();
  }
  const actions = {
    'sow-all': () => sow(indices), 'harvest-all': () => harvest(indices), close, buy: purchase,
    sound: () => toggle('sound'), auto: () => toggle('auto'),
    minus: () => changeQty(quantity - 1), plus: () => changeQty(quantity + 1), dozen: () => changeQty(12)
  };
  panel.addEventListener('cancel', e => { e.preventDefault(); close(); });
  document.addEventListener('click', event => {
    if (event.target === panel) {
      const r = panel.getBoundingClientRect();
      if (event.clientX < r.left || event.clientX > r.right || event.clientY < r.top || event.clientY > r.bottom) close();
      return;
    }
    const button = event.target.closest('button');
    if (!button || button.disabled) return;
    const d = button.dataset;
    if (d.plot !== undefined) return plotAction(+d.plot);
    if (d.seed) return select(d.seed);
    if (d.crop) { shopId = d.crop; return renderPanel(); }
    if (d.wear) return dress(d.wear);
    if (d.choose) return pick(d.choose);
    if (actions[d.action]) return actions[d.action]();
    const page = d.action === 'talents' && state.pending.length ? 'choice' : d.action;
    if (pages[page]) { play(); open(page); }
  });

  let painted = 0, saved = 0;
  function frame(now) {
    const dt = clock.tick(now, !document.hidden);
    if (dt) {
      const sale = Farm.advance(state, dt);
      if (sale) onSale(sale, true);
      if (now - painted > 180) { renderField(); painted = now; }
      if (now - saved > 3000) { save(); saved = now; }
    }
    requestAnimationFrame(frame);
  }
  function suspend() { clock.reset(); save(); }
  document.addEventListener('visibilitychange', suspend);
  window.addEventListener('pagehide', suspend);
  window.addEventListener('pageshow', clock.reset);
  refresh();
  requestAnimationFrame(frame);
})();
