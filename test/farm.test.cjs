const test = require('node:test');
const assert = require('node:assert/strict');
const F = require('../farm.js');
const all = Array.from({length: 12}, (_, i) => i);
const fixed = () => .5;

function clearField() {
  const s = F.newFarm();
  s.plots.fill(null);
  return s;
}

test('only visible frames count, even after a hidden tab, a reload or sleep', () => {
  const clock = F.playClock();
  const s = clearField();
  F.sow(s, [0]);
  for (const [t, visible] of [[0,true],[30,true],[50,false],[10000,false],[60000,true],[60040,true],[300000,true]]) {
    F.advance(s, clock.tick(t, visible));
  }
  assert.equal(s.played, 70);
  assert.equal(s.plots[0].left, 23930);
  clock.reset();
  const loaded = F.restore(JSON.stringify(s));
  F.advance(loaded, clock.tick(999999, true));
  assert.deepEqual(loaded, s);
  F.advance(loaded, 23929);
  assert.equal(F.harvest(loaded, [0]), null);
  F.advance(loaded, 1);
  assert.equal(F.harvest(loaded, [0]).total, 22);
});

test('first sale pays once, carries XP, and preserves three unique offers on reload', () => {
  const s = F.newFarm();
  const sale = F.harvest(s, all, fixed);
  assert.deepEqual([sale.count,sale.total,sale.xp,s.coins,s.level,s.xp], [6,536,91,1216,2,49]);
  assert.equal(new Set(s.pending[0].ids).size, 3);
  const resumed = F.restore(JSON.stringify(s));
  assert.deepEqual(resumed.pending, s.pending);
  assert.equal(F.harvest(resumed, all), null);
  assert.equal(F.choose(resumed, 'invalid'), false);
  const key = s.pending[0].ids[2];
  assert.equal(F.choose(resumed, key), true);
  assert.equal(F.choose(resumed, key), false);
  assert.equal(resumed.effects[key], 1);
});

test('one sale can award multiple levels without dropping pending talents', () => {
  const s = clearField();
  s.seeds.pumpkin = 12;
  F.sow(s, all, 'pumpkin');
  F.advance(s, 180000);
  F.harvest(s, all, fixed);
  assert.deepEqual(s.pending.map(o => o.level), [2,4]);
  const first = s.pending[0].ids[0];
  F.choose(s, first);
  F.choose(s, first);
  assert.equal(s.effects[first], 2);
  assert.equal(s.xp, 87);
});

test('all talents increase money and leave time and XP alone', () => {
  for (const [id, expected] of Object.entries({purse:290, bounty:240, clover:464, gift:580, crown:336, crystal:302})) {
    const s = clearField();
    s.effects[id] = 1;
    s.sold = 4;
    F.sow(s, [0], 'pumpkin');
    assert.equal(s.plots[0].left, 180000);
    F.advance(s, 180000);
    const sale = F.harvest(s, [0], () => 0);
    assert.equal(sale.xp, 32);
    assert.equal(sale.total, expected, id);
    assert.equal(s.coins, 680 + expected);
    assert.equal(s.earned, expected);
  }
});

test('batch sale and individual taps agree for stacked income and rounding', () => {
  const s = F.newFarm();
  for (const id of F.talentIds) s.effects[id] = 2;
  const taps = structuredClone(s);
  const sale = F.harvest(s, all, () => .1);
  let sum = 0;
  for (const i of all) sum += F.harvest(taps, [i], () => .1)?.total || 0;
  assert.equal(sale.total, sum);
  for (const field of ['earned', 'coins', 'xp', 'level', 'pending', 'sold']) assert.deepEqual(s[field], taps[field]);
});

test('seed counts, planting and wardrobe costs are enforced', () => {
  const s = clearField();
  assert.equal(F.wear(s, 'bunny'), false);
  assert.equal(F.buy(s, 'pumpkin', 12), false);
  assert.equal(F.buy(s, 'corn', -1), false);
  assert.equal(F.buy(s, 'tomato', 2), true);
  assert.deepEqual([s.coins,s.seeds.tomato,s.selected],[648,10,'tomato']);
  assert.equal(F.sow(s, [0,0,1]), 2);
  assert.equal(F.sow(s, all), 8);
  assert.equal(s.seeds.tomato, 0);
  assert.equal(F.sow(s, all), 0);
  s.coins = 1200;
  assert.equal(F.wear(s, 'bunny'), true);
  F.wear(s, 'farmer');
  F.wear(s, 'bunny');
  assert.deepEqual([s.coins,s.outfit,s.owned.length], [0,'bunny',2]);
  assert.deepEqual(F.restore(JSON.stringify(s)),s);
});

test('auto mode requires level 3, preserves crop type and never buys seeds', () => {
  const s = clearField();
  s.seeds.corn = 2;
  s.auto = true;
  F.sow(s, [2], 'corn');
  assert.equal(F.advance(s, 75000), null);
  s.level = 3;
  assert.equal(F.advance(s, 20).count, 1);
  assert.deepEqual(s.plots[2], {id:'corn',left:75000});
  assert.equal(s.seeds.corn, 0);
  assert.equal(F.advance(s, 75000).count, 1);
  assert.equal(s.plots[2], null);
  assert.equal(s.coins, 680 + 78 * 2);
});

test('the emergency seed is given only to players with no other way forward', () => {
  const s = clearField();
  for (const id of F.cropIds) s.seeds[id] = 0;
  assert.equal(F.rescue(s), false);
  s.coins = 0;
  assert.equal(F.rescue(s), true);
  assert.equal(F.rescue(s), false);
  assert.equal(F.sow(s,[0]), 1);
  assert.equal(F.rescue(s), false);
});

test('invalid save payloads do not reach the rendering layer', () => {
  assert.equal(F.restore('not a save'), null);
  for (const patch of [{plots:[]}, {coins:-1}, {selected:'not-a-crop'}, {level:0}, {effects:{}}, {outfit:'unknown'}]) {
    assert.equal(F.restore(JSON.stringify({...F.newFarm(), ...patch})), null);
  }
});
