const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../dist'),base='https://sosocz.github.io/portfolio/';
for(const route of ['', 'off-track/','on-track/','projets/','calendar/']){
 const s=fs.readFileSync(path.join(root,route,'index.html'),'utf8'),head=s.slice(0,s.indexOf('</head>'));
 assert.equal((head.match(/<head>/g)||[]).length,1,route+' must have a single head');
 const canon=[...head.matchAll(/<link\b(?=[^>]*rel="canonical")[^>]*href="([^"]+)"[^>]*>/g)].map(m=>m[1]);
 assert.deepEqual(canon,[base+route]);
 assert(!head.includes('cosmicvenus18.chatgpt.site'));assert(!head.includes('assyah-m.chatgpt.site'));
 const blocks=[...head.matchAll(/<script type="application\/ld\+json">([\s\S]*?)<\/script>/g)];assert.equal(blocks.length,1);
 const graph=JSON.parse(blocks[0][1])['@graph'];assert(graph.find(x=>x['@type']==='Person'&&x.url===base));
 assert(graph.find(x=>x.url===base+route&&x.about?.['@id']===base+'#person'));
 assert((head.match(/<title>/g)||[]).length===1);
}
const urls=[...fs.readFileSync(path.join(root,'sitemap.xml'),'utf8').matchAll(/<loc>(.*?)<\/loc>/g)].map(m=>m[1]);
assert.deepEqual(urls,['','off-track/','on-track/','projets/','calendar/'].map(p=>base+p));
assert(fs.readFileSync(path.join(root,'robots.txt'),'utf8').includes('Sitemap: '+base+'sitemap.xml'));
console.log('PASS: all main canonicals, titles, entity identifiers, structured data and sitemap URLs agree on the GitHub portfolio origin.');
