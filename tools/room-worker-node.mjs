// Test bridge for the unchanged browser worker, using a real Node worker thread.
import {parentPort,workerData} from 'node:worker_threads';
const queued=[];
globalThis.self={postMessage:(data,transfer)=>parentPort.postMessage(data,transfer)};
parentPort.on('message',data=>self.onmessage?self.onmessage({data}):queued.push(data));
await import(workerData.url);
for(const data of queued)self.onmessage({data});
