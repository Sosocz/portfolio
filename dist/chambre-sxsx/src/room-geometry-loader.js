import {MeshoptDecoder} from '../assets/meshopt_decoder.js';
import {createRoomMeshoptDecoder} from './room-meshopt-async.js?v=batch-20261205';
const roomDecoder=createRoomMeshoptDecoder();
addEventListener('pagehide',()=>roomDecoder.dispose(),{once:true});

const asset=path=>new URL(path,document.baseURI).href;
async function loadPacked(loader,modelName,bufferName,meshopt=false){
  const [modelResponse,bufferResponse]=await Promise.all([fetch(asset(modelName)),fetch(asset(bufferName))]);
  if(!modelResponse.ok||!bufferResponse.ok)throw new Error('Room geometry download failed');
  const model=await modelResponse.json(),packed=await bufferResponse.arrayBuffer();
  const signature=new Uint8Array(packed,0,2);
  const binary=signature[0]===31&&signature[1]===139
    ?await new Response(new Blob([packed]).stream().pipeThrough(new DecompressionStream('gzip'))).arrayBuffer()
    :packed;
  const url=URL.createObjectURL(new Blob([binary]));
  model.buffers[0].uri=url;
  if(meshopt)loader.setMeshoptDecoder(roomDecoder);
  try{return await loader.parseAsync(JSON.stringify(model),new URL('./',document.baseURI).href)}
  finally{URL.revokeObjectURL(url)}
}

export async function loadRoomGeometry(loader){
  if(typeof DecompressionStream!=='undefined'){
    if(MeshoptDecoder.supported){
      try{return await loadPacked(loader,'chambre-sxsx.meshopt.gltf','chambre-sxsx.meshopt.bin.gz',true)}
      catch(error){console.warn('Using original lossless room geometry',error)}
    }
    try{return await loadPacked(loader,'chambre-sxsx.optimized.gltf','chambre-sxsx.bin.gz')}
    catch(error){console.warn('Using original room files',error)}
  }
  return loader.loadAsync(asset('chambre-sxsx.gltf'));
}
