/* The simulation stores only played time. No wall-clock timestamp enters a save. */
(function (root) {
  'use strict';

  const crops = {
    carrot:     { name: '胡萝卜', seconds: 24,  cost: 8,  price: 22,  xp: 6 },
    tomato:     { name: '番茄',   seconds: 45,  cost: 16, price: 44,  xp: 10 },
    corn:       { name: '玉米',   seconds: 75,  cost: 28, price: 78,  xp: 15 },
    strawberry: { name: '草莓',   seconds: 120, cost: 48, price: 138, xp: 22 },
    pumpkin:    { name: '南瓜',   seconds: 180, cost: 82, price: 232, xp: 32 }
  };
  const outfits = {
    farmer: { name: '晴天小满', cost: 0 },
    bunny:  { name: '莓莓兔', cost: 1200 },
    bee:    { name: '蜂蜜布丁', cost: 3600 },
    wizard: { name: '星夜魔法师', cost: 9600 }
  };
  const talents = {
    purse:   { name: '金牌农场', text: '所有作物的基础售价提高 25%' },
    bounty:  { name: '粒粒生金', text: '每卖出一份作物，多得 8 金币' },
    clover:  { name: '幸运草', text: '每份作物有 18% 的概率获得双倍金币' },
    gift:    { name: '常客回礼', text: '每卖出 5 份，第 5 份额外赚 150% 金币' },
    crown:   { name: '精品订单', text: '玉米、草莓和南瓜的基础售价提高 45%' },
    crystal: { name: '聚宝水晶', text: '每持有 100 金币，基础售价提高 5%，最多提高 40%' }
  };
  const cropIds = Object.keys(crops);
  const talentIds = Object.keys(talents);
  const emptyCounts = (keys) => Object.fromEntries(keys.map(key => [key, 0]));
  const xpNeeded = level => 60 + (level - 1) * 45;
  const nextChoice = level => level + 2 - level % 2;
  const has = (map, key) => Object.hasOwn(map, key);
  const validNumber = n => Number.isSafeInteger(n) && n >= 0;
  const plant = (id, ratio = 0) => ({ id, left: Math.round(crops[id].seconds * 1000 * (1 - ratio)) });

  function newFarm() {
    return {
      version: 1, coins: 680, level: 1, xp: 18, played: 0, earned: 0, sold: 0,
      selected: 'carrot', seeds: { carrot: 12, tomato: 8, corn: 6, strawberry: 5, pumpkin: 3 },
      plots: [
        plant('carrot', 1), plant('tomato', 1), plant('corn', 1), plant('strawberry', .53),
        plant('tomato', .20), plant('pumpkin', 1), plant('corn', .51), plant('carrot', 1),
        null, plant('strawberry', 1), plant('pumpkin', .05), null
      ],
      outfit: 'farmer', owned: ['farmer'], effects: emptyCounts(talentIds), pending: [],
      sound: true, auto: false, lastSale: null
    };
  }

  // Validate before restoring. All names and image paths originate in the catalogues above.
  function restore(json) {
    try {
      const s = JSON.parse(json);
      const correct = s?.version === 1 && [s.level, s.coins, s.xp, s.sold, s.earned].every(validNumber)
        && s.level > 0 && s.xp < xpNeeded(s.level) && Number.isFinite(s.played) && s.played >= 0
        && typeof s.auto === 'boolean' && typeof s.sound === 'boolean'
        && has(crops, s.selected) && cropIds.every(key => validNumber(s.seeds[key]))
        && has(outfits, s.outfit) && Array.isArray(s.owned) && s.owned.includes(s.outfit)
        && s.owned.every(key => has(outfits, key)) && s.owned.includes('farmer')
        && Array.isArray(s.plots) && s.plots.length === 12 && s.plots.every(p => !p ? p === null :
          has(crops, p.id) && Number.isFinite(p.left) && p.left >= 0 && p.left <= crops[p.id].seconds * 1000)
        && talentIds.every(key => validNumber(s.effects[key]))
        && Array.isArray(s.pending) && s.pending.every(o => validNumber(o.level) && o.level <= s.level
          && Array.isArray(o.ids) && o.ids.length === 3 && new Set(o.ids).size === 3 && o.ids.every(id => has(talents, id)))
        && (!s.lastSale || ['total', 'base', 'count', 'xp', 'lucky', 'gift'].every(k => validNumber(s.lastSale[k])));
      return correct ? s : null;
    } catch { return null; }
  }

  function buy(s, id, amount) {
    if (!has(crops, id) || !validNumber(amount) || !amount || amount > 99) return false;
    const debit = crops[id].cost * amount;
    if (s.coins < debit) return false;
    s.coins -= debit;
    s.seeds[id] += amount;
    s.selected = id;
    return true;
  }

  function wear(s, id) {
    if (!has(outfits, id)) return false;
    if (!s.owned.includes(id)) {
      if (s.coins < outfits[id].cost) return false;
      s.coins -= outfits[id].cost;
      s.owned.push(id);
    }
    s.outfit = id;
    return true;
  }

  function sow(s, indices, id = s.selected) {
    if (!has(crops, id)) return 0;
    let planted = 0;
    for (const i of indices) {
      if (!s.seeds[id]) break;
      if (s.plots[i] !== null) continue;
      s.plots[i] = plant(id);
      s.seeds[id]--;
      planted++;
    }
    return planted;
  }

  function draw(level, random) {
    const pool = [...talentIds];
    const ids = Array.from({ length: 3 }, () => pool.splice(Math.floor(random() * pool.length), 1)[0]);
    return { level, ids };
  }

  function choose(s, id) {
    if (!s.pending[0]?.ids.includes(id)) return false;
    s.pending.shift();
    s.effects[id]++;
    return true;
  }

  // Calculate each sale in plot order. Batch sales and individual taps pay identically.
  function unitPrice(s, id) {
    const { purse, bounty, crown, crystal } = s.effects;
    const extraPercent = 25 * purse + (crops[id].seconds >= 60 ? 45 * crown : 0)
      + 5 * Math.min(8, Math.floor(s.coins / 100)) * crystal;
    return Math.round(crops[id].price * (100 + extraPercent) / 100) + bounty * 8;
  }

  function harvest(s, indices, random = Math.random) {
    const sale = { total: 0, base: 0, xp: 0, count: 0, lucky: 0, gift: 0 };
    const previousLevel = s.level;
    const items = [];
    for (const i of indices) {
      const p = s.plots[i];
      if (p?.left !== 0) continue;
      const crop = crops[p.id];
      const price = unitPrice(s, p.id);
      let crits = 0;
      for (let n = 0; n < s.effects.clover; n++) {
        if (random() < .18) crits++;
      }
      const gift = (s.sold + 1) % 5 === 0 && s.effects.gift;
      const coins = Math.round(price * (1 + crits + (gift ? 1.5 * gift : 0)));
      sale.lucky += crits;
      if (gift) sale.gift++;
      sale.base += crop.price;
      sale.total += coins;
      sale.xp += crop.xp;
      sale.count++;
      s.coins += coins;
      s.earned += coins;
      s.sold++;
      s.plots[i] = null;
      items.push({ index: i, id: p.id, coins });
    }
    if (!items.length) return null;
    s.xp += sale.xp;
    while (s.xp >= xpNeeded(s.level)) {
      s.xp -= xpNeeded(s.level);
      s.level++;
      if (s.level % 2 === 0) s.pending.push(draw(s.level, random));
    }
    s.lastSale = sale;
    return { ...sale, items, previousLevel };
  }

  function advance(s, ms) {
    if (!Number.isFinite(ms) || ms <= 0) return null;
    s.played += ms;
    const ready = [];
    s.plots.forEach((p, i) => {
      if (!p) return;
      p.left = Math.max(0, p.left - ms);
      if (!p.left) ready.push(i);
    });
    if (!s.auto || s.level < 3 || !ready.length) return null;
    const sold = harvest(s, ready);
    for (const item of sold.items) sow(s, [item.index], item.id);
    return sold;
  }

  // A backgrounded tab and a sleeping device cannot award catch-up time.
  function playClock() {
    let previous = null;
    return {
      reset() { previous = null; },
      tick(stamp, visible) {
        const elapsed = previous === null ? 0 : stamp - previous;
        previous = visible ? stamp : null;
        return visible && elapsed > 0 && elapsed < 2000 ? elapsed : 0;
      }
    };
  }

  // A free carrot prevents a soft lock after spending the last coins on an outfit.
  function rescue(s) {
    if (s.coins >= crops.carrot.cost || s.plots.some(Boolean) || cropIds.some(id => s.seeds[id])) return false;
    s.seeds.carrot = 1;
    s.selected = 'carrot';
    return true;
  }

  const api = { crops, cropIds, outfits, talents, talentIds, newFarm, restore, xpNeeded, nextChoice,
    buy, wear, sow, harvest, choose, unitPrice, advance, playClock, rescue };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.Farm = api;
})(globalThis);
