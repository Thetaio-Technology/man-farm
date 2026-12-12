(() => {
  'use strict';
  const { cropIds, crops, outfits, talentIds, talents } = Farm;
  const names = {farmer:'河谷农夫', bunny:'白露花匠', bee:'林间旅人', wizard:'夜空观测员'};
  const merchants = [['bunny','花房'],['bee','旅店'],['wizard','茶馆']];
  const $ = id => document.getElementById(id);
  const fmt = n => n.toLocaleString('en-US');
  const pad = n => String(n).padStart(2,'0');
  const duration = seconds => `${pad(Math.floor(seconds/60))}:${pad(seconds%60)}`;
  const pretty = n => n < 10000 ? fmt(n) : `${(n/10000).toFixed(1)}万`;
  const pic = key => window.farmArtwork?.[key] || `valley/${key}.png`;
  const img = (key,alt='') => `<img src="${pic(key)}" alt="${alt}">`;
  const food = id => img(`garden/${id}`,crops[id].name);
  const goods = id => img(`goods/${id}`);
  const ico = name => window.controlIcons[name];
  const cash = n => `<span class="cash">${goods('coin')}${fmt(n)}</span>`;
  const tool = (action,icon,title) => `<button data-action="${action}" class="tool" aria-label="${title}" title="${title}">${ico(icon)}</button>`;
  const dialog = $('panel');
  const clock = Farm.playClock();
  const key = 'xiaoman.valley.2';
  let s, storage = true, page = '', shopId, quantity = 1, receipt, timer, audio;
  try {
    s = Farm.restore(localStorage.getItem(key)) || Farm.restore(localStorage.getItem('xiaoman.farm.1'));
  } catch { storage = false; }
  s ||= Farm.newFarm();
  if (!Market.valid(s.market)) s.market = Market.fresh();
  const m = s.market;
  const all = Array.from({length:12},(_,i)=>i);
  const panels = {
    market:['market','河谷集市',market], receipt:['market','集市账单',bill],
    shop:['shop','种子商店',shop], wardrobe:['wardrobe','农场衣橱',wardrobe],
    talents:['talent','农场天赋',skills], choice:['talent','选择天赋',choice],
    profile:['wheat','农场手记',profile], settings:['wheat','设置',settings]
  };
  function save() {
    try { localStorage.setItem(key,JSON.stringify(s)); storage = true; }
    catch { storage = false; }
  }
  function say(html) {
    const el = $('message');
    clearTimeout(timer);
    el.innerHTML = html;
    el.hidden = false;
    timer = setTimeout(()=>{el.hidden = true;},2300);
  }
  function chime(notes=[524]) {
    if (!s.sound || !window.AudioContext || document.hidden) return;
    try {
      audio ||= new AudioContext();
      if (audio.state === 'suspended') audio.resume().catch(()=>{});
      notes.forEach((note,i)=>{
        const now=audio.currentTime+i*.082, osc=audio.createOscillator(), amp=audio.createGain();
        osc.frequency.value=note;
        amp.gain.setValueAtTime(.001,now);
        amp.gain.exponentialRampToValueAtTime(.076,now+.008);
        amp.gain.exponentialRampToValueAtTime(.001,now+.25);
        osc.connect(amp).connect(audio.destination);
        osc.start(now);osc.stop(now+.28);
      });
    } catch { /* Some embedded browsers disable audio. */ }
  }
  function motion(node, frames, duration=360) {
    if (!matchMedia('(prefers-reduced-motion: reduce)').matches) node.animate(frames,{duration,easing:'ease-out'});
  }
  for (const b of document.querySelectorAll('[data-icon]')) b.innerHTML = ico(b.dataset.icon);
  $('seeds').innerHTML = cropIds.map(id=>`<button class="seed" data-seed="${id}">${food(id)}<b></b><span>${crops[id].name}</span></button>`).join('');
  $('field').innerHTML = all.map(i=>`<button data-plot="${i}"></button>`).join('');
  const plots = [...$('field').children];
  function hud() {
    $('level').textContent=`Lv.${s.level}`;
    $('coins').textContent=pretty(s.coins);
    $('xp').textContent=`${s.xp} / ${Farm.xpNeeded(s.level)} EXP`;
    $('xp-fill').style.width=`${s.xp/Farm.xpNeeded(s.level)*100}%`;
    $('avatar').src=pic(`folk/${s.outfit}-face`);
    $('actor').src=pic(`folk/${s.outfit}`);
    $('sound').innerHTML=ico(s.sound?'Volume2':'VolumeX');
    $('sound').title=s.sound?'关闭声音':'开启声音';
    $('sound').setAttribute('aria-pressed',s.sound);
    $('pending').hidden=!s.pending.length;
    $('pending').textContent=s.pending.length;
    $('supply').hidden=!m.local.some(Boolean);
    $('helper').hidden=s.level<3;
    $('helper').setAttribute('aria-pressed',s.auto);
    $('helper').innerHTML=ico(s.auto?'Pause':'Play')+`自动收种 · ${s.auto?'开':'关'}`;
    const full=s.plots.every(Boolean), action=document.querySelector('.action');
    action.dataset.action=full?'market':'sow-all';
    action.title=full?'集市拼单':'把选中的种子种入空地';
    action.innerHTML=goods(full?'market':'seedbag')+`<span>${full?'去集市':'一键播种'}</span>`;
    for (const b of $('seeds').children) {
      const id=b.dataset.seed, c=crops[id], count=s.seeds[id];
      b.setAttribute('aria-pressed',s.selected===id);
      b.classList.toggle('sold-out',!count);
      b.querySelector('b').textContent=count>999?'999+':`×${count}`;
      b.title=`${c.name} ×${count} · ${duration(c.seconds)} · 售 ${Farm.unitPrice(s,id)} 金币`;
      b.setAttribute('aria-label',b.title);
    }
  }
  function field() {
    let count=0;
    s.plots.forEach((p,i)=>{
      const b=plots[i], c=p && crops[p.id];
      const pct=p ? 1-p.left/(1000*c.seconds) : 0;
      const step=!p?'empty':!p.left?'ripe':pct>.34?'young':'sprout';
      const id=p?`${p.id}-${step}`:'empty';
      if (b.dataset.id!==id) {
        b.dataset.id=id;
        b.dataset.step=step;
        b.innerHTML=!p ? `<span class="empty">${ico('Plus')}</span>` :
          img(`garden/${step==='sprout'?'sprout':id}`)+(p.left?
            '<span class="remaining"><i></i><b></b></span>':`<span class="ready">${ico('Check')}</span>`);
      }
      const left=p?duration(Math.ceil(p.left/1000)):'';
      const label=!p?`播种${crops[s.selected].name}`:p.left?`${c.name} · ${left}`:`出售${c.name} · ${Farm.unitPrice(s,p.id)} 金币`;
      if (b.title!==label) {
        b.title=label;
        b.setAttribute('aria-label',`菜地 ${i+1}，${label}`);
      }
      if (p?.left===0) count++;
      if (p?.left) {
        const bar=b.querySelector('.remaining');
        bar.style.setProperty('--progress',`${pct*100}%`);
        if (bar.lastChild.textContent!==left) bar.lastChild.textContent=left;
      }
    });
    $('ripe-count').hidden=!count;
    $('ripe-count').textContent=count;
    const waiting=dialog.querySelector('#waiting');
    if (waiting) waiting.textContent=count ? `${count} 块可收` : '返回农场';
  }
  function sync() {
    if (Farm.rescue(s)) say('收到一颗胡萝卜种子');
    save();hud();field();
  }
  function sold(sale,automatic=false) {
    Market.consign(m,sale,cropIds);
    sync();
    if (dialog.open) {
      if (!['receipt','choice'].includes(page)) render();
      return;
    }
    const grant=s.pending.some(o=>o.level>sale.previousLevel);
    if (!automatic) chime(grant?[523,659,784,1047]:[659,988]);
    if (grant && !automatic) return open('choice');
    for (const item of sale.items) {
      const r=plots[item.index].getBoundingClientRect(), gain=document.createElement('b');
      gain.className='gain';gain.innerHTML=cash(item.coins);
      gain.style.left=`${r.x+r.width*.5}px`;gain.style.top=`${r.y+r.height*.3}px`;
      $('effects').append(gain);
      setTimeout(()=>gain.remove(),1080);
    }
    motion($('coins'),[{color:'#fff3bf'},{color:'#ffca53',transform:'translateY(-4px)'},{transform:'none'}]);
    say(`${sale.count} 份入市 ${cash(sale.total)} <span>+${sale.xp} EXP</span>${sale.lucky?' · 幸运翻倍':''}${sale.gift?' · 常客回礼':''}${grant?' · 新天赋':''}`);
  }
  function harvest(indices) {
    const sale=Farm.harvest(s,indices);
    if (sale) sold(sale);
    else say('暂无成熟作物');
  }
  function sow(indices) {
    if (s.plots.every(Boolean)) return open('market');
    if (!s.seeds[s.selected]) return open('shop',s.selected);
    const n=Farm.sow(s,indices);
    if (!n) return;
    chime([330,494]);sync();
    motion($('actor'),[{transform:'rotate(0deg)'},{transform:'rotate(7deg)'},{transform:'rotate(0deg)'}]);
    say(`${food(s.selected)} 播种 ${crops[s.selected].name} ×${n} · ${duration(crops[s.selected].seconds)}`);
  }
  function plot(i) {
    const p=s.plots[i];
    if (!p) return sow([i]);
    if (!p.left) return harvest([i]);
    say(`${food(p.id)} ${crops[p.id].name} · ${duration(Math.ceil(p.left/1000))} 后成熟`);
  }

  function market() {
    const value=Market.score(m);
    const remaining=m.picks.filter(n=>n<0).length;
    const blocked=remaining && !Market.best(m,m.picks);
    const stock=cropIds.map((id,i)=>`<span class="portion ${value.left[i]?'':'zero'}" title="${crops[id].name} · 自产每份加 ${Market.bonuses[i]} 金币">
      ${food(id)}<b>×${value.left[i]}</b><small>自产 ${m.local[i]}</small></span>`).join('');
    const rows=m.orders.map((row,r)=>`<div class="buyer"><div>${img(`folk/${merchants[r][0]}-face`)}<b>${merchants[r][1]}</b></div>
      ${row.map(([list,reward],c)=>{
        const checked=m.picks[r]===c;
        const trial=Market.trial(m,r,c);
        const missed=trial.left.findIndex(n=>n<0);
        const note=trial.ok?`${reward} 金币`:`缺${crops[cropIds[missed]].name}`;
        const content=[...list].map(i=>crops[cropIds[i]].name).join('、');
        return `<button class="order" data-order="${r}${c}" aria-pressed="${checked}" ${trial.ok?'':'disabled'} title="${content} · ${note}" aria-label="${merchants[r][1]}，${content}，${note}">
          <span>${[...list].map(i=>food(cropIds[i])).join('')}</span>${trial.ok?cash(reward):`<small>${note}</small>`}${checked?ico('Check'):''}</button>`;
      }).join('')}</div>`).join('');
    const policies=Market.rules.map(([title,note],i)=>`<button data-policy="${i}" aria-pressed="${m.perk===i}"><b>${title}</b><small>${note}</small></button>`).join('');
    return `<div class="label"><b>第 ${m.rounds+1} 车 · 车内剩余</b><button class="link" data-action="close">${ico('Sprout')}<span id="waiting">返回农场</span></button></div>
      <div class="cargo">${stock}</div>
      <div class="label"><b>客商订单 <em>${3-remaining}/3</em></b><span class="row-tools"><small>${blocked?'库存冲突，需换单':''}</small>${tool('hint','Lightbulb','配货建议')}${tool('clear','RotateCcw','重新配货')}</span></div>
      <div class="orders">${rows}</div>
      <div class="policies">${policies}</div>
      <div class="line bottom"><div><b>本车预计 ${cash(value.total)}</b><small>订单 ${value.pay} · 策略 +${value.extra} · 自产 +${value.premium}</small></div>
        <button class="primary" data-action="settle" ${remaining?'disabled':''}>${remaining?`还差 ${remaining} 单`:`结账 ${ico('ArrowRight')}`}</button></div>`;
  }
  function hint() {
    let suggested=Market.best(m,m.picks);
    if (!suggested) {
      suggested=Market.best(m);
      const r=m.picks.findIndex((p,i)=>p!==-1 && p!==suggested.picks[i]);
      return notify(`先撤回${merchants[r][1]}的订单，重新分配库存`);
    }
    const i=m.picks.indexOf(-1);
    if (i<0) return notify(`这组订单适合「${Market.rules[suggested.perk][0]}」，可得 ${suggested.total} 金币`);
    const b=dialog.querySelector(`[data-order="${i}${suggested.picks[i]}"]`);
    b.classList.add('hint');b.focus({preventScroll:true});
    notify(`${merchants[i][1]} · 推荐第 ${suggested.picks[i]+1} 单`);
  }
  function bill() {
    const t=receipt, top=t.optimum;
    const diff=top.total-t.total;
    return `<div class="bill"><div>${goods(diff?'purse':'crown')}<h3>${diff?'第 '+m.rounds+' 车已成交':'本车最高收益'}</h3>${cash(t.total)}</div>
      <div class="line"><span>订单收入</span>${cash(t.pay)}</div>
      <div class="line"><span>${Market.rules[t.perk][0]}</span>${cash(t.extra)}</div>
      <div class="line"><span>自产加价 · ${t.used.reduce((a,b)=>a+b,0)} 份</span>${cash(t.premium)}</div>
      ${diff?`<details><summary>还能多赚 ${diff} 金币</summary><p>最佳配法 · ${merchants.map((v,i)=>`${v[1]}第 ${top.picks[i]+1} 单`).join('，')}</p><p>${Market.rules[top.perk][0]} · 合计 ${top.total} 金币</p></details>`:''}
      <div class="line bottom"><button class="link" data-action="close">${ico('Sprout')}<span id="waiting">返回农场</span></button><button class="primary" data-action="market">下一车 ${ico('ArrowRight')}</button></div></div>`;
  }
  function shop() {
    const rows=cropIds.map(id=>{
      const c=crops[id];
      return `<button class="crop" data-crop="${id}" aria-pressed="${id===shopId}">${food(id)}<span><b>${c.name}</b><small>持有 ${s.seeds[id]}</small></span>
        <span>${ico('Clock3')}${duration(c.seconds)}</span><span>售 ${Farm.unitPrice(s,id)}</span><span>+${c.xp} EXP</span>${cash(c.cost)}</button>`;
    }).join('');
    const price=quantity*crops[shopId].cost;
    return `<div class="label"><b>种子目录</b>${cash(s.coins)}</div><div class="shop-rows">${rows}</div>
      <div class="line bottom"><div class="stepper">${tool('minus','Minus','减少数量')}<b>${quantity}</b>${tool('plus','Plus','增加数量')}<button data-action="dozen">12 颗</button></div>
      <button class="primary" data-action="buy" ${s.coins<price?'disabled':''}>${s.coins<price?'金币不足':'购买'} ${cash(price)}</button></div>`;
  }
  function wardrobe() {
    const cards=Object.entries(outfits).map(([id,o])=>{
      const wearing=s.outfit===id,owned=s.owned.includes(id);
      return `<button class="suit" data-wear="${id}" aria-pressed="${wearing}" ${wearing||(!owned&&s.coins<o.cost)?'disabled':''}>${img(`folk/${id}`)}<b>${names[id]}</b><span>${wearing?'已穿戴':owned?'换上':cash(o.cost)}</span></button>`;
    }).join('');
    return `<div class="label"><b>已拥有 ${s.owned.length}/4</b>${cash(s.coins)}</div><div class="suits">${cards}</div>`;
  }
  function skills() {
    return `<div class="label"><b>下次天赋 · Lv.${Farm.nextChoice(s.level)}</b><span>已选 ${Math.floor(s.level/2)-s.pending.length} 次</span></div>
      <div class="skills">${talentIds.map(id=>`<div class="skill">${goods(id)}<div><b>${talents[id].name}</b> <em>${s.effects[id]?`${s.effects[id]} 层`:''}</em><small>${talents[id].text}</small></div></div>`).join('')}</div>`;
  }
  function choice() {
    const option=s.pending[0];
    const cards=option.ids.map(id=>`<button class="option" data-choose="${id}">${goods(id)}<b>${talents[id].name}</b><span>${talents[id].text}</span><em>${s.effects[id]?`叠加至 ${s.effects[id]+1} 层`:'选择'}${ico('ArrowRight')}</em></button>`).join('');
    return `<div class="label"><b>Lv.${option.level} · 永久增益</b><span>三选一</span></div><div class="choices">${cards}</div><div class="line bottom">
      ${s.lastSale?`<span>上次售出 ${s.lastSale.count} 份 ${cash(s.lastSale.total)}</span>`:''}<button class="link" data-action="close">稍后选择</button></div>`;
  }
  function profile() {
    const t=s.lastSale;
    const rows=[['农场等级',`Lv.${s.level} · ${s.xp} / ${Farm.xpNeeded(s.level)} EXP`],['在线时间',duration(Math.floor(s.played/1000))],['收获总量',`${fmt(s.sold)} 份`],['集市成交',`${m.rounds} 车`],['集市收入',cash(m.earned)],['累计收入',cash(s.earned)]];
    return `${rows.map(([a,b])=>`<div class="line stat"><span>${a}</span><b>${b}</b></div>`).join('')}
      ${t?`<p class="report">上次收获 ${t.count} 份 · 原价 ${t.base} 金币 · 天赋 +${t.total-t.base}</p>`:''}
      <div class="line bottom"><span>下一次天赋 · Lv.${Farm.nextChoice(s.level)}</span><button class="primary" data-action="talents">天赋 ${ico('ChevronRight')}</button></div>`;
  }
  function settings() {
    const switches=[['sound','游戏音效'],['auto','自动收种']].map(([k,t])=>`<div class="line stat"><b>${t}</b><span class="row-tools">${k==='auto'&&s.level<3?'Lv.3 解锁':''}<button data-action="${k}" role="switch" aria-label="${t}" aria-checked="${s[k]}" ${k==='auto'&&s.level<3?'disabled':''}><i></i></button></span></div>`).join('');
    return `${switches}<div class="line stat"><span>本地进度</span><b>${storage?'已保存':'浏览器未允许存档'}</b></div>
      <div class="line bottom"><button data-action="profile" class="link">${ico('BookOpen')}农场手记</button><button class="primary" data-action="close">返回农场</button></div>`;
  }

  function notify(text) {
    const note=$('notice');
    note.textContent=text;note.hidden=false;
    setTimeout(()=>note.hidden=true,2300);
  }
  function render() {
    const [icon,title,make]=panels[page];
    const active=document.activeElement;
    const target=dialog.contains(active) && active!==dialog ? Object.entries(active.dataset)[0]:null;
    const offset=dialog.querySelector('.content')?.scrollTop||0;
    dialog.dataset.page=page;
    dialog.innerHTML=`<header><h2 id="panel-title">${goods(icon)}${title}</h2>${tool('close','X','关闭')}</header><section class="content">${make()}</section><div id="notice" hidden role="status"></div>`;
    dialog.querySelector('.content').scrollTop=offset;
    if (target) dialog.querySelector(`[data-${target[0]}="${target[1]}"]`)?.focus({preventScroll:true});
    field();
  }
  function open(which,id) {
    $('message').hidden=true;
    if (which==='shop') { shopId=id||s.selected; quantity=1; }
    page=which==='talents' && s.pending.length?'choice':which;
    render();
    if (!dialog.open) dialog.showModal();
    dialog.querySelector('.content').scrollTop=0;
  }
  function close() {
    dialog.close();page='';dialog.replaceChildren();
  }
  function select(id) {
    if (!s.seeds[id]) return open('shop',id);
    s.selected=id;sync();chime();
    say(`${food(id)} ${crops[id].name} · ${duration(crops[id].seconds)} · 售 ${cash(Farm.unitPrice(s,id))}`);
  }
  function pick(id) {
    if (!Farm.choose(s,id)) return;
    sync();chime([523,659,784]);
    if (s.pending.length) return open('choice');
    close();say(`${goods(id)} ${talents[id].name} · ${s.effects[id]} 层`);
  }
  function wear(id) {
    if (!Farm.wear(s,id)) return;
    sync();close();chime([587,880]);say(names[id]);
  }
  function buy() {
    if (!Farm.buy(s,shopId,quantity)) return;
    sync();close();chime([660,988]);say(`${food(shopId)} ${crops[shopId].name}种子 +${quantity}`);
  }
  function toggle(k) {
    if (k==='auto' && s.level<3) return;
    s[k]=!s[k];sync();chime();
    if (page) render();
    else if(k==='auto') say(s.auto?'自动收种已开启':'自动收种已关闭');
  }
  function changeQty(n) { quantity=Math.max(1,Math.min(99,n));render(); }
  function settle() {
    receipt=Market.settle(s);
    if (!receipt) return;
    sync();chime([523,659,784,1047]);open('receipt');
  }
  const actions={close,buy,settle,hint,
    'sow-all':()=>sow(all),'harvest-all':()=>harvest(all),
    minus:()=>changeQty(quantity-1),plus:()=>changeQty(quantity+1),dozen:()=>changeQty(12),
    sound:()=>toggle('sound'),auto:()=>toggle('auto'),clear:()=>{m.picks=[-1,-1,-1];save();render();}
  };
  dialog.addEventListener('cancel',e=>{e.preventDefault();close();});
  document.addEventListener('click',e=>{
    if (e.target===dialog) {
      const r=dialog.getBoundingClientRect();
      if(e.clientX<r.left||e.clientX>r.right||e.clientY<r.top||e.clientY>r.bottom) close();
      return;
    }
    const button=e.target.closest('button');
    if (!button || button.disabled) return;
    const d=button.dataset;
    if (d.plot!==undefined) return plot(+d.plot);
    if (d.seed) return select(d.seed);
    if (d.wear) return wear(d.wear);
    if (d.choose) return pick(d.choose);
    if (d.crop) {shopId=d.crop;return render();}
    if (d.order) {
      const trial=Market.trial(m,+d.order[0],+d.order[1]);
      if (!trial.ok) return;
      m.picks=trial.picks;save();chime([440,554]);return render();
    }
    if (d.policy!==undefined) {m.perk=+d.policy;save();chime();return render();}
    if (actions[d.action]) return actions[d.action]();
    if (panels[d.action]) {chime();open(d.action);}
  });
  let painted=0,saved=0;
  function frame(now) {
    const dt=clock.tick(now,!document.hidden);
    if (dt) {
      const sale=Farm.advance(s,dt);
      if (sale) sold(sale,true);
      if (now-painted>190) {field();painted=now;}
      if (now-saved>3000) {save();saved=now;}
    }
    requestAnimationFrame(frame);
  }
  function suspend() { clock.reset();save(); }
  document.addEventListener('visibilitychange',suspend);
  window.addEventListener('pagehide',suspend);
  window.addEventListener('pageshow',clock.reset);
  sync();
  if (!storage) say('浏览器没有允许本地存档');
  requestAnimationFrame(frame);
})();
