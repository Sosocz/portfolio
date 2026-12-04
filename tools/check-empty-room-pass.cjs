// Exercise actual renderer methods: transparent room backdrop and legacy fallback.
const fs=require('node:fs'),vm=require('node:vm'),assert=require('node:assert/strict');
const source=fs.readFileSync(__dirname+'/../dist/portfolio-runtime.js','utf8');
const start=source.indexOf('class O9');
const pipelineStart=source.indexOf('renderPipeline(){',start);
const pipelineEnd=source.indexOf('update(){',pipelineStart);
const resizeStart=source.indexOf('resize(){',start);
const resizeEnd=source.indexOf('setScenePlaneDimensions(){',resizeStart);
let clears=0,renders=0,resizes=0;
const renderer={setRenderTarget(){},render(){renders++}};
const methods=vm.runInNewContext('(class {'+source.slice(pipelineStart,pipelineEnd)+source.slice(resizeStart,resizeEnd)+'})',{
 clearRoomHelmetTarget(instance,target){assert.equal(instance,renderer);assert.equal(target.width,1);assert.equal(target.height,1);clears++}
}).prototype;
const target={width:1,height:1,texture:{uniformTransparentPixel:true},setSize(){resizes++}};
const state={staticEmptyDiffuse:true,isRendering:true,defaultRenderTarget:target,
 gl:{renderer:{instance:renderer},sizes:{width:1920,height:1080,pixelRatio:1.25}},
 renderPlane:{mesh:{material:{uniforms:{tDefaultDiffuse:{value:null}}}}},
 headDefault:{resize(){}},responsive(){},setScenePlaneDimensions(){},defaultScene:{},camera:{}};
for(let i=0;i<120;i++)methods.renderPipeline.call(state);
assert.equal(clears,1,'a constant transparent texture is prepared once');
assert.equal(renders,0,'no empty scene rasterization across 120 frames');
assert.equal(state.renderPlane.mesh.material.uniforms.tDefaultDiffuse.value,target.texture);
methods.resize.call(state);assert.equal(resizes,0,'a one-pixel constant needs no full-screen reallocation');
state.staticEmptyDiffuse=false;methods.renderPipeline.call(state);methods.resize.call(state);
assert.equal(renders,1,'legacy/debug scene still renders');assert.equal(resizes,1,'legacy/debug dimensions still resize');
state.isRendering=false;methods.renderPipeline.call(state);assert.equal(renders,1);
// Exercise the real world teardown and ensure both distinct target types are freed.
const worldStart=source.indexOf('class l9');const destroyStart=source.indexOf('destroy(){',worldStart);const destroyEnd=source.indexOf('cleanMaterial(',destroyStart);
// Extract until the next method declaration, not its call within destroy().
const boundary=source.indexOf('}cleanMaterial(',destroyStart)+1;
const destroy=vm.runInNewContext('(class {'+source.slice(destroyStart,boundary)+'})').prototype.destroy;
let disposed=0,removed=0;
const empty={dispose(){disposed++}},regular={dispose(){disposed++}};
const mesh=()=>({geometry:{dispose(){}},material:{dispose(){}}});
destroy.call({gl:{isDebug:false,scene:{remove(){removed++}},renderer:{instance:{setRenderTarget(){},clear(){}}}},scenes:[{defaultRenderTarget:empty,renderPlane:{mesh:mesh()}},{defaultRenderTarget:regular,renderTarget:regular,renderPlane:{mesh:mesh()}}]});
assert.equal(disposed,2,'dispose each framebuffer once, including head targets previously leaked on navigation');
assert.equal(removed,2);
console.log('PASS: one transparent initialization, zero empty draws in 120 frames, no full-size reallocations, legacy/debug unchanged, complete target cleanup.');
// A fully opaque plane occludes the base background at scroll zero. Restore it
// on the first shrinking/moving/inactive frame; never cull legacy/debug output.
const rendererStart=source.indexOf('class $9');
const updateStart=source.indexOf('update(){',rendererStart),updateEnd=source.indexOf('resize(){',updateStart);
const update=vm.runInNewContext('(class {'+source.slice(updateStart,updateEnd)+'})').prototype.update;
const head={id:'head',staticEmptyDiffuse:true,isRendering:true,renderPlane:{bounds:{left:0,top:0,width:1280,height:800},mesh:{}},renderPipeline(){}};
const background={id:'background',renderPlane:{mesh:{visible:true}},renderPipeline(){}};
const pass={gl:{sizes:{width:1280,height:800},world:{scenes:[head,background]},scene:{},camera:{instance:{}}},instance:{setRenderTarget(){},clear(){},render(){}}};
update.call(pass);assert.equal(background.renderPlane.mesh.visible,false);
for(const [field,value] of [['width',1279.99],['height',799.99],['left',.01],['top',.01]]){
 const old=head.renderPlane.bounds[field];head.renderPlane.bounds[field]=value;
 update.call(pass);assert.equal(background.renderPlane.mesh.visible,true,'any uncovered strip keeps its exact background');head.renderPlane.bounds[field]=old;
}
head.isRendering=false;update.call(pass);assert.equal(background.renderPlane.mesh.visible,true);
head.isRendering=true;head.staticEmptyDiffuse=false;update.call(pass);assert.equal(background.renderPlane.mesh.visible,true);
head.staticEmptyDiffuse=true;update.call(pass);assert.equal(background.renderPlane.mesh.visible,false,'return to the full room viewport resumes occlusion');
console.log('PASS: covered background culled only at exact coverage; restored for scrolling, resize, legacy/debug and return navigation.');
