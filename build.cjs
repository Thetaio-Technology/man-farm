// Run with Node 20+ to package the game as one local HTML page.
const fs = require('node:fs');
const path = require('node:path');
const read = name => fs.readFileSync(path.join(__dirname, name), 'utf8');
const table = {};
const image = key => {
  const png = fs.readFileSync(path.join(__dirname,'valley',`${key}.png`));
  return `data:image/png;base64,${png.toString('base64')}`;
};
const inline = text => text.replace(/valley\/([\w-]+\/[\w-]+)\.png/g, (_, key) => image(key));
const { cropIds, talentIds, outfits } = require('./farm.js');
for (const name of cropIds) {
  for (const suffix of ['', '-young', '-ripe']) table[`garden/${name}${suffix}`] = image(`garden/${name}${suffix}`);
}
for (const person of Object.keys(outfits)) {
  for (const suffix of ['', '-face']) table[`folk/${person}${suffix}`] = image(`folk/${person}${suffix}`);
}
for (const name of [...talentIds,'coin','market','shop','wheat','wardrobe','talent','basket','seedbag']) {
  table[`goods/${name}`] = image(`goods/${name}`);
}
table['garden/sprout'] = image('garden/sprout');
const scripts = ['controls.js','farm.js','market.js','valley.js'];
const script = `window.farmArtwork=${JSON.stringify(table)};\n` + scripts.map(read).join('\n');
const page = inline(read('index.html'))
  .replace('<link rel="stylesheet" href="valley.css">', () => `<style>\n${inline(read('valley.css'))}\n</style>`)
  .replace(/\s*<script defer src="\w+\.js"><\/script>/g, '')
  .replace('</body>', () => `<script>\n${script}\n</script>\n</body>`);
const output = '小满农场·河谷集市.html';
fs.writeFileSync(path.join(__dirname, output), page);
console.log(`${output}: ${Math.ceil(Buffer.byteLength(page) / 1024)} KiB`);
