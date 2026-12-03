// Precompile the vendor's generated Embind bindings at build time.
// Browsers can then decode the same KTX2 textures without unsafe-eval.
const fs = require('node:fs');
const path = require('node:path');
const vm = require('node:vm');
const target = path.resolve(__dirname, '../dist/assets/gl/basis/basis_transcoder.js');
const source = fs.readFileSync(process.argv[2] || target, 'utf8');
const factories = new Map();
const marker = 'function newFunc(constructor,argumentList){';
if (source.includes('basisCspFactories')) throw new Error('Already precompiled; use the original vendor source to rebuild.');
const instrumented = source.replace(marker, marker + 'if(constructor===Function)recordFactory(argumentList);');
const moduleObject = {exports:{}};
const context = {module:moduleObject,exports:moduleObject.exports,require,console,process,Buffer,
  __dirname:path.dirname(target),__filename:target,TextDecoder,TextEncoder,WebAssembly,
  setTimeout,clearTimeout,performance,recordFactory(args){factories.set(JSON.stringify(args),args);}};
vm.runInNewContext(instrumented,context,{filename:target});
(async () => {
  const basis = await moduleObject.exports({wasmBinary:fs.readFileSync(path.join(path.dirname(target),'basis_transcoder.wasm'))});
  basis.initializeBasis();
  if (!factories.size) throw new Error('No bindings captured');
  const entries = [...factories].map(([key,args]) => JSON.stringify(key)+':function('+args.slice(0,-1).join(',')+'){'+args.at(-1)+'}');
  const replacement = 'var basisCspFactories={'+entries.join(',')+'};function newFunc(constructor,argumentList){if(constructor===Function){var factory=basisCspFactories[JSON.stringify(argumentList)];if(!factory)throw new Error("Uncompiled Basis binding");return factory;}return Reflect.construct(constructor,argumentList);}';
  const start = source.indexOf(marker), end = source.indexOf('function createJsInvoker(',start);
  if (start<0||end<0) throw new Error('Unexpected vendor version');
  let result=source.slice(0,start)+replacement+source.slice(end);
  // Method callers depend on the texture at runtime. Use the equivalent
  // ordinary closure instead of generating JavaScript for each signature.
  const callerStart=result.indexOf('var __emval_get_method_caller=');
  const callerEnd=result.indexOf('var __emval_get_module_property=',callerStart);
  if(callerStart<0||callerEnd<0)throw new Error('Unexpected method caller');
  const caller='var __emval_get_method_caller=(argCount,argTypes,kind)=>{var types=emval_lookupTypes(argCount,argTypes);var retType=types.shift();var invokerFunction=function(obj,func,destructorsRef,args){var offset=0;var values=types.map(type=>{var value=type.readValueFromPointer(args+offset);offset+=type.argPackAdvance;return value;});var rv=kind===1?Reflect.construct(func,values):func.apply(obj,values);if(!retType.isVoid)return emval_returnValue(retType,destructorsRef,rv);};return emval_addMethodCaller(createNamedFunction("methodCaller",invokerFunction));};';
  result=result.slice(0,callerStart)+caller+result.slice(callerEnd);
  fs.writeFileSync(target,result);
  console.log('Precompiled '+factories.size+' Basis binding factories; texture data and WASM unchanged.');
})();
