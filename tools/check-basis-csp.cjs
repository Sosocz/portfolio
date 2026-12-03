// Compare the patched CSP-safe decoder with its original vendor version.
// Usage: node tools/check-basis-csp.cjs /path/to/original/basis_transcoder.js
const fs=require('node:fs'),path=require('node:path'),assert=require('node:assert/strict');
const root=path.resolve(__dirname,'../dist/assets/gl');
const original=require(path.resolve(process.argv[2]));
const patched=require(path.join(root,'basis/basis_transcoder.js'));
function files(dir){return fs.readdirSync(dir,{withFileTypes:true}).flatMap(f=>f.isDirectory()?files(path.join(dir,f.name)):[path.join(dir,f.name)]);}
(async()=>{
 const wasmBinary=fs.readFileSync(path.join(root,'basis/basis_transcoder.wasm'));
 const modules=await Promise.all([original({wasmBinary}),patched({wasmBinary})]);
 modules.forEach(m=>m.initializeBasis());
 let count=0;
 for(const file of files(root).filter(f=>f.endsWith('.ktx2'))){
  const data=fs.readFileSync(file);
  const results=modules.map(m=>{
   const k=new m.KTX2File(data);
   assert(k.isValid(),file);assert(k.startTranscoding(),file);
   const width=k.getWidth(),height=k.getHeight(),levels=k.getLevels();
   const bytes=new Uint8Array(k.getImageTranscodedSizeInBytes(0,0,0,13));
   assert(k.transcodeImage(bytes,0,0,0,13,0,-1,-1),file);
   k.close();k.delete();
   return {width,height,levels,bytes};
  });
  assert.deepEqual(results[0],results[1],file+' decoded differently');count++;
 }
 assert(count>0);console.log('PASS: '+count+' KTX2 textures decode to identical dimensions, levels and RGBA bytes with the CSP-safe decoder.');
})().catch(error=>{console.error(error);process.exitCode=1;});
