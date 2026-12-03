const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const code=fs.readFileSync(__dirname+'/../dist/portfolio-runtime.js','utf8');
const start=code.indexOf('function portfolioNeedsGraphics()');
assert(start>=0,'Graphics must be requested only by pages containing a scene.');
const end=code.indexOf('async function syncPortfolioWorld()',start);
let needsGraphics=false,constructors=0,loads=0,resolveLoad;
const context={Promise,document:{querySelector(){return needsGraphics?{}:null},documentElement:{classList:{add(){}}}},
 eR:{isWebGL2Available:()=>true},RQ:class{constructor(){constructors++;this.isLoaded=false}load(){loads++;return new Promise(resolve=>resolveLoad=resolve)}},
 bI:null,portfolioGraphicsReady:Promise.resolve(),portfolioGraphicsStarted:false,console};
vm.createContext(context);vm.runInContext(code.slice(start,end),context);
(async()=>{
 await context.ensurePortfolioGraphics();assert.equal(constructors,0);assert.equal(loads,0);
 needsGraphics=true;
 const first=context.ensurePortfolioGraphics(),second=context.ensurePortfolioGraphics();
 assert.equal(constructors,1);assert.equal(loads,1,'overlapping navigation must share the same download');
 resolveLoad();await Promise.all([first,second]);
 needsGraphics=false;await context.ensurePortfolioGraphics();
 needsGraphics=true;await context.ensurePortfolioGraphics();
 assert.equal(loads,1,'returning to the home page reuses ready graphics');
 const a=code.indexOf('async loadRoomBackdropAssets(){'),b=code.indexOf('loadAssetAttempt(loader,',a);
 assert(a>=0&&b>a);
 const C=vm.runInNewContext('(class {'+code.slice(a,b)+'})',{window:{landoGL:{assets:{textures:{noise:{texture:'noise.webp'}},fonts:{brier:{atlas:'brier.webp',json:'brier.json'},mona:{atlas:'mona.webp',json:'mona.json'}}}}},K0:1,DC:2});
 const files=[];const assets=new C();assets.textures={noise:{texture:null}};assets.fonts={brier:{},mona:{}};
 assets.customTextureLoader=assets.customFontLoader=async(url,assign)=>{files.push(url);assign({})};
 await assets.loadRoomBackdropAssets();
 assert.deepEqual(files.sort(),['brier.json','brier.webp','mona.json','mona.webp','noise.webp']);
 assert(code.includes('createDormantRoomHead()')&&code.includes('createDormantRoomHelmet()'));
 const updateStart=code.indexOf('update(){if(this.isLoaded&&!document.hidden)'),updateEnd=code.indexOf('resize(){',updateStart);
 const Engine=vm.runInNewContext('(class {'+code.slice(updateStart,updateEnd)+'})',{document:{hidden:false}});
 let clock=0,draws=0;
 const engine=new Engine();engine.isLoaded=true;engine.time={tick(){clock++}};
 engine.mouse={update(){}};engine.world={scenes:[],update(){draws++}};engine.renderer={update(){draws++}};
 engine.update();assert.equal(clock,1);assert.equal(draws,0,'no background GPU work after leaving the last graphics scene');
 engine.world.scenes.push({});engine.update();assert.equal(draws,2,'rendering resumes on return');
 console.log('PASS: no GPU/download on text pages, one shared graphics load across navigation, five required backdrop assets, no hidden legacy portrait/helmet setup.');
})().catch(error=>{console.error(error);process.exitCode=1;});
