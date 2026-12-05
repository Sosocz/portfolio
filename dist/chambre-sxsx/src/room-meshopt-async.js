import {MeshoptDecoder} from '../assets/meshopt_decoder.js';

// Keep the renderer thread available while decoding the same lossless bytes.
// A single local worker avoids competing with rendering on small devices.
export function createRoomMeshoptDecoder(WorkerClass=globalThis.Worker,timeoutMs=20000){
  let worker=null,startup=null,startupReject=null,readyTimer=null,disabled=!WorkerClass,nextId=0;
  const pending=new Map();let queued=[],flushPending=false;
  function flush(){
    flushPending=false;const jobs=queued;queued=[];
    if(disabled||!jobs.length)return;
    try{worker.postMessage({type:'decode-batch',jobs},jobs.map(job=>job.source.buffer))}
    catch(error){disable(error)}
  }
  function disable(error){
    disabled=true;clearTimeout(readyTimer);startupReject?.(error);startupReject=null;
    worker?.terminate();worker=null;
    for(const job of pending.values()){clearTimeout(job.timer);job.reject(error)}
    pending.clear();queued=[];
  }
  function start(){
    if(startup)return startup;
    startup=new Promise((resolve,reject)=>{
      startupReject=reject;
      try{
        worker=new WorkerClass(new URL('./room-meshopt-worker.js?v=batch-20261205',import.meta.url),{type:'module'});
        readyTimer=setTimeout(()=>disable(new Error('Room decoder startup timed out')),timeoutMs);
        worker.onmessage=({data})=>{
          if(data.type==='ready'){clearTimeout(readyTimer);startupReject=null;resolve();return}
          if(data.type==='startup-error'){disable(new Error(data.error));return}
          if(data.type!=='decoded-batch')return;
          for(const item of data.items){
            const job=pending.get(item.id);if(!job)continue;
            pending.delete(item.id);clearTimeout(job.timer);
            if(item.output)job.resolve(item.output);else job.reject(new Error(item.error));
          }
        };
        worker.onerror=event=>{event.preventDefault?.();disable(new Error('Room decoder worker failed'))};
        worker.onmessageerror=()=>disable(new Error('Room decoder message failed'));
      }catch(error){disable(error)}
    });
    return startup;
  }
  return {
    supported:MeshoptDecoder.supported,ready:MeshoptDecoder.ready,
    async decodeGltfBufferAsync(count,size,source,mode,filter){
      if(!disabled){
        try{
          await start();
          if(disabled)throw new Error('Room decoder unavailable');
          return await new Promise((resolve,reject)=>{
            const id=++nextId,copy=new Uint8Array(source);
            const timer=setTimeout(()=>disable(new Error('Room decode timed out')),timeoutMs);
            pending.set(id,{resolve,reject,timer});
            queued.push({id,count,size,source:copy,mode,filter});
            if(!flushPending){flushPending=true;queueMicrotask(flush)}
          });
        }catch{/* Same local decoder on the main thread if workers are unavailable. */}
      }
      return MeshoptDecoder.decodeGltfBufferAsync(count,size,source,mode,filter);
    },
    dispose(){disable(new Error('Room decoder disposed'))}
  };
}
