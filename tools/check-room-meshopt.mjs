import fs from 'node:fs';
import path from 'node:path';
import zlib from 'node:zlib';
import assert from 'node:assert/strict';
import {fileURLToPath,pathToFileURL} from 'node:url';
const root=path.resolve(path.dirname(fileURLToPath(import.meta.url)),'../dist/chambre-sxsx');
const {MeshoptDecoder}=await import(pathToFileURL(path.join(root,'assets/meshopt_decoder.js')));
await MeshoptDecoder.ready;
const original=JSON.parse(fs.readFileSync(path.join(root,'chambre-sxsx.optimized.gltf'),'utf8'));
const model=JSON.parse(fs.readFileSync(path.join(root,'chambre-sxsx.meshopt.gltf'),'utf8'));
const raw=zlib.gunzipSync(fs.readFileSync(path.join(root,'chambre-sxsx.bin.gz')));
const packed=zlib.gunzipSync(fs.readFileSync(path.join(root,'chambre-sxsx.meshopt.bin.gz')));
for(const key of Object.keys(original))if(!['buffers','bufferViews','extensionsUsed','extensionsRequired'].includes(key))assert.deepEqual(model[key],original[key],key+' changed');
assert.equal(model.bufferViews.length,original.bufferViews.length);
for(let i=0;i<model.bufferViews.length;i++){
 const before=original.bufferViews[i],view=model.bufferViews[i],ext=view.extensions.EXT_meshopt_compression;
 const decoded=new Uint8Array(view.byteLength);
 MeshoptDecoder.decodeGltfBuffer(decoded,ext.count,ext.byteStride,packed.subarray(ext.byteOffset,ext.byteOffset+ext.byteLength),ext.mode,ext.filter);
 assert.equal(Buffer.compare(decoded,raw.subarray(before.byteOffset||0,(before.byteOffset||0)+before.byteLength)),0,'view '+i+' changed');
 for(const key of Object.keys(before))if(!['buffer','extensions'].includes(key))assert.deepEqual(view[key],before[key]);
}
assert(fs.statSync(path.join(root,'chambre-sxsx.meshopt.bin.gz')).size<fs.statSync(path.join(root,'chambre-sxsx.bin.gz')).size);
console.log('PASS: all '+model.bufferViews.length+' persisted geometry blocks are byte-identical; scene, materials, nodes, meshes, UVs and textures unchanged; compressed transport is smaller.');
