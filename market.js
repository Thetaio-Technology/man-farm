/* 河谷集市: the co-op supplies a fixed crate. Matching farm produce earns a premium once. */
(function (root) {
  'use strict';
  const stock = [4, 3, 2, 2, 1];
  const bonuses = [3, 5, 9, 15, 26];
  const first = [
    [['400', 26], ['013', 18], ['002', 17]],
    [['423', 30], ['113', 19], ['021', 17]],
    [['324', 34], ['301', 21], ['001', 15]]
  ];
  const rules = [
    ['缤纷拼盘', '每单三种菜 +12'],
    ['批量供货', '每单有同种菜 +14'],
    ['南瓜留拍', '有剩余南瓜 +35']
  ];
  const empty = () => [-1, -1, -1];
  const amount = n => Number.isSafeInteger(n) && n >= 0;
  const triple = xs => Array.isArray(xs) && xs.length === 3;
  function fresh() {
    return { orders: first, picks: empty(), perk: 0, rounds: 0, earned: 0, local: [0,0,0,0,0] };
  }
  function valid(m) {
    return m && amount(m.rounds) && amount(m.earned) && [0,1,2].includes(m.perk)
      && Array.isArray(m.local) && m.local.length === 5 && m.local.every(amount)
      && triple(m.picks) && m.picks.every(n => [-1,0,1,2].includes(n))
      && triple(m.orders) && m.orders.every(row => triple(row) && row.every(card =>
        Array.isArray(card) && typeof card[0] === 'string' && /^[0-4]{3}$/.test(card[0]) && amount(card[1])))
      && score(m).ok && best(m) !== null;
  }
  function consign(m, sale, ids) {
    for (const item of sale.items) m.local[ids.indexOf(item.id)]++;
  }
  function score(m, picks = m.picks, perk = m.perk) {
    const left = stock.slice();
    let pay = 0, extra = 0;
    picks.forEach((column, row) => {
      if (column < 0) return;
      const [list, reward] = m.orders[row][column];
      for (const id of list) left[id]--;
      pay += reward;
      const kinds = new Set(list).size;
      if (perk === 0 && kinds === 3) extra += 12;
      if (perk === 1 && kinds === 2) extra += 14;
    });
    if (perk === 2 && left[4] === 1 && pay) extra += 35;
    const used = stock.map((n, i) => Math.min(n - left[i], m.local[i]));
    const premium = used.reduce((total, n, i) => total + n * bonuses[i], 0);
    return { left, pay, extra, used, premium, total: pay + extra + premium, ok: left.every(n => n >= 0) };
  }
  function trial(m, row, column) {
    const picks = m.picks.slice();
    picks[row] = picks[row] === column ? -1 : column;
    return { picks, ...score(m, picks) };
  }
  // There are only 27 routes and 3 policies. Enumerate them for a hint or a fair score.
  function best(m, locked = empty()) {
    let top = null;
    for (let n = 0; n < 27; n++) {
      const picks = [Math.floor(n / 9), Math.floor(n / 3) % 3, n % 3];
      if (locked.some((x,i) => x !== -1 && x !== picks[i])) continue;
      for (let perk = 0; perk < 3; perk++) {
        const value = score(m, picks, perk);
        if (value.ok && (!top || value.total > top.total)) top = { ...value, picks, perk };
      }
    }
    return top;
  }
  function deal(random) {
    const pools = [['014','024','134','234','034'], ['012','013','023','123'], ['001','002','003','011','112','223','133','033','022','113']];
    const pick = options => options[Math.floor(random() * options.length)];
    for (let attempt = 0; attempt < 40; attempt++) {
      const orders = Array.from({ length: 3 }, () => {
        const row = pools.map((options, i) => [pick(options), (i === 0 ? 24 : 13) + Math.floor(random() * 11)]);
        for (let i = 2; i >= 1; i--) {
          const j = Math.floor(random() * (i + 1));
          [row[i], row[j]] = [row[j], row[i]];
        }
        return row;
      });
      const m = { ...fresh(), orders };
      let withPumpkin = false, withoutPumpkin = false;
      for (let n = 0; n < 27; n++) {
        const result = score(m, [Math.floor(n / 9), Math.floor(n / 3) % 3, n % 3]);
        if (result.ok && result.left[4]) withoutPumpkin = true;
        if (result.ok && !result.left[4]) withPumpkin = true;
      }
      if (withPumpkin && withoutPumpkin) return orders;
    }
    return first;
  }
  function settle(state, random = Math.random) {
    const m = state.market;
    if (m.picks.includes(-1)) return null;
    const value = score(m);
    if (!value.ok) return null;
    const optimum = best(m);
    const result = { ...value, optimum, perk: m.perk, orders: m.orders, picks: m.picks };
    m.local = m.local.map((v, i) => v - value.used[i]);
    m.rounds++;
    m.earned += value.total;
    state.coins += value.total;
    state.earned += value.total;
    m.orders = deal(random);
    m.picks = empty();
    return result;
  }
  const api = { stock, bonuses, rules, fresh, valid, consign, score, trial, best, settle };
  if (typeof module === 'object' && module.exports) module.exports = api;
  else root.Market = api;
})(globalThis);
