import {MeshoptDecoder} from '../assets/meshopt_decoder.js';

MeshoptDecoder.ready.then(()=>self.postMessage({type:'ready'})).catch(error=>{
  self.postMessage({type:'startup-error',error:String(error)});
});
self.onmessage=async({data})=>{
  if(data.type!=='decode')return;
  try{
    await MeshoptDecoder.ready;
    const output=new Uint8Array(data.count*data.size);
    MeshoptDecoder.decodeGltfBuffer(output,data.count,data.size,data.source,data.mode,data.filter);
    self.postMessage({type:'decoded',id:data.id,output},[output.buffer]);
  }catch(error){self.postMessage({type:'decode-error',id:data.id,error:String(error)})}
};
