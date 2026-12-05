import fs from 'node:fs';
import zlib from 'node:zlib';
import assert from 'node:assert/strict';
import {Worker} from 'node:worker_threads';
import {createRoomMeshoptDecoder} from '../dist/chambre-sxsx/src/room-meshopt-async.js';
const root=new URL('../dist/chambre-sxsx/',import.meta.url);
const model=JSON.parse(fs.readFileSync(new URL('chambre-sxsx.meshopt.gltf',root)));
const original=JSON.parse(fs.readFileSync(new URL('chambre-sxsx.optimized.gltf',root)));
const packed=zlib.gunzipSync(fs.readFileSync(new URL('chambre-sxsx.meshopt.bin.gz',root)));
const raw=zlib.gunzipSync(fs.readFileSync(new URL('chambre-sxsx.bin.gz',root)));
let postedBatches=0;
class BrowserWorkerBridge{
 constructor(url){
  this.worker=new Worker(new URL('./room-worker-node.mjs',import.meta.url),{workerData:{url:url.href}});
  this.worker.on('message',data=>this.onmessage?.({data}));
  this.worker.on('error',error=>this.onerror?.({error,preventDefault(){}}));
 }
 postMessage(data,transfer){postedBatches++;this.worker.postMessage(data,transfer)}
 terminate(){return this.worker.terminate()}
}
const decoder=createRoomMeshoptDecoder(BrowserWorkerBridge);
await decoder.ready;
try{
 await Promise.all(model.bufferViews.map(async(view,i)=>{
  const ext=view.extensions.EXT_meshopt_compression,before=original.bufferViews[i];
  const source=packed.subarray(ext.byteOffset,ext.byteOffset+ext.byteLength);
  const output=await decoder.decodeGltfBufferAsync(ext.count,ext.byteStride,source,ext.mode,ext.filter);
  assert.equal(Buffer.compare(output,raw.subarray(before.byteOffset||0,(before.byteOffset||0)+before.byteLength)),0,'worker view '+i);
 }));
 assert.equal(postedBatches,1,'all concurrently ready geometry views share one transfer batch');
 assert(packed.byteLength>0,'transfers must never detach shared original geometry');
}finally{decoder.dispose()}
const view=model.bufferViews[0],ext=view.extensions.EXT_meshopt_compression,before=original.bufferViews[0];
const input=packed.subarray(ext.byteOffset,ext.byteOffset+ext.byteLength),expected=raw.subarray(before.byteOffset||0,(before.byteOffset||0)+before.byteLength);
class Unavailable{constructor(){throw Error('Feature blocked')}}
class Silent{terminate(){}}
class Crashed{constructor(){queueMicrotask(()=>this.onerror?.({preventDefault(){}}))}terminate(){}}
class CrashDuringDecode{
 constructor(){queueMicrotask(()=>this.onmessage?.({data:{type:'ready'}}))}
 postMessage(){this.onerror({preventDefault(){}})}terminate(){}
}
for(const WorkerClass of [Unavailable,Silent,Crashed,CrashDuringDecode]){
 const fallback=createRoomMeshoptDecoder(WorkerClass,20);
 try{
  const output=await fallback.decodeGltfBufferAsync(ext.count,ext.byteStride,input,ext.mode,ext.filter);
  assert.equal(Buffer.compare(output,expected),0,'same bytes after worker startup/crash/timeout failure');
 }finally{fallback.dispose()}
}
console.log('PASS: '+model.bufferViews.length+' blocks decoded on a real worker are byte-identical; input retained; unavailable/crashed/timed-out workers fall back without hanging.');
