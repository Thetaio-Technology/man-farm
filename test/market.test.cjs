const test = require('node:test');
const assert = require('node:assert/strict');
const Farm = require('../farm.js');
const M = require('../market.js');
const farm = () => ({ ...Farm.newFarm(), market: M.fresh() });

test('market is playable on an empty warehouse, and only complete valid orders pay', () => {
  const s = farm();
  const m = s.market;
  assert.equal(M.settle(s), null);
  m.picks[0] = 0;
  assert.equal(M.trial(m, 2, 0).ok, false);
  m.picks = [0,0,0];
  assert.equal(M.settle(s), null);
  m.picks = [0,1,1];
  const result = M.settle(s);
  assert.deepEqual([result.pay,result.extra,result.premium], [66,12,0]);
  assert.deepEqual([s.coins,s.earned,s.xp,m.earned,m.rounds],[758,78,18,78,1]);
  assert.equal(M.settle(s), null);
});

test('consignments from manual and automatic harvests persist and get exactly one premium', () => {
  const s = farm();
  M.consign(s.market, Farm.harvest(s,[0,1,2,5,7,9]), Farm.cropIds);
  assert.deepEqual(s.market.local, [2,1,1,1,1]);
  s.market.picks = [0,1,1];
  const r = Farm.restore(JSON.stringify(s));
  assert.ok(M.valid(r.market));
  const result = M.settle(r);
  assert.equal(result.premium, 52);
  assert.deepEqual(r.market.local,[0,0,1,0,0]);
  r.level = 3;
  r.auto = true;
  M.consign(r.market, Farm.advance(r,180000),Farm.cropIds);
  assert.deepEqual(r.market.local,[0,1,2,1,1]);
});

test('the three policies favor different order sets, including a reserved pumpkin', () => {
  const m = M.fresh();
  const picks = [2,1,1];
  assert.ok(M.score(m,picks).ok);
  assert.deepEqual([0,1,2].map(p => M.score(m,picks,p).extra), [12,28,35]);
  assert.equal(M.score(m,[0,1,1],2).extra,0);
  assert.equal(M.best(m,[0,0,-1]), null);
  assert.equal(M.best(m,[0,-1,-1]).picks[0],0);
});

test('each deal has a solution with and without pumpkin, even on fallback', () => {
  const s=farm();
  let seed=321;
  const rnd=()=> (seed=seed*48271%2147483647)/2147483647;
  for(let i=0; i<120; i++) {
    const m = s.market;
    assert.ok(M.valid(m));
    const feasible = new Set();
    for(let n=0; n<27; n++) {
      const route = [Math.floor(n/9),Math.floor(n/3)%3,n%3];
      const r = M.score(m,route);
      if(r.ok) feasible.add(r.left[4]);
    }
    assert.equal(feasible.size,2);
    const best=M.best(m);
    m.picks=best.picks;
    m.perk=best.perk;
    assert.equal(M.settle(s,i%11?rnd:()=>0).total,best.total);
  }
});
