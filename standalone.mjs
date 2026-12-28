import { readFile,writeFile } from 'node:fs/promises';
const source=name=>readFile(new URL('./web/'+name,import.meta.url));
const css=(await source('desk.css')).toString();
const html=(await source('index.html')).toString()
  .replace('<link rel="stylesheet" href="desk.css">',()=>'<style>'+css+'</style>')
  .replace(/<script defer src="[^"]+"><\/script>/g,'')
  .replace('src="duck.png"','src="data:image/png;base64,'+(await source('duck.png')).toString('base64')+'"');
const js=(await source('meter.js')).toString()+'\n'+(await source('desk.js')).toString();
if(/<\/script/i.test(js))throw Error('Unsafe script terminator');
const out=html.replace('</body>',()=>'<script>\n'+js+'\n</script>\n</body>');
const license=(await readFile(new URL('./LICENSE',import.meta.url),'utf8')).replace(/\r\n/g,'\n');
const build=out.replace(/\r\n/g,'\n')+'\n<!-- Deckwave Duck · AGPL-3.0-only · https://github.com/waypostmaster/deckwave-duck\n'+license+'\n-->\n';
await writeFile('Deckwave-Duck.html',build,{flag:'wx'});
