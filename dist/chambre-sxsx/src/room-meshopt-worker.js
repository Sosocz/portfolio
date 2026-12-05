import {MeshoptDecoder} from '../assets/meshopt_decoder.js';

MeshoptDecoder.ready.then(()=>self.postMessage({type:'ready'})).catch(error=>{
  self.postMessage({type:'startup-error',error:String(error)});
});
self.onmessage=async({data})=>{
  if(data.type!=='decode-batch')return;
  await MeshoptDecoder.ready;
  const items=[],buffers=[];
  for(const job of data.jobs){
    try{
      const output=new Uint8Array(job.count*job.size);
      MeshoptDecoder.decodeGltfBuffer(output,job.count,job.size,job.source,job.mode,job.filter);
      items.push({id:job.id,output});buffers.push(output.buffer);
    }catch(error){items.push({id:job.id,error:String(error)})}
  }
  self.postMessage({type:'decoded-batch',items},buffers);
};
