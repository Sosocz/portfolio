/* The embedded room becomes visible only after its first real 3D frame. */
(()=>{
 const embedded=parent!==window||new URL(location.href).searchParams.has('embed');
 const attempt=Math.max(0,Number(new URL(location.href).searchParams.get('room-attempt'))||0);
 const fallback=()=>document.getElementById('room-fallback');
 const notify=(type,data={})=>{if(parent!==window)parent.postMessage({type,...data},location.origin)};
 let retryTimer=null;
 window.SXSXRoomRecoveryInstalled=true;
 window.SXSXRoomVisible=true;
 window.SXSXRoomBooting=true;
 function state(value){
  document.documentElement.dataset.roomState=value;
  if(fallback())fallback().hidden=embedded||value==='ready';
 }
 function restart(next){const url=new URL(location.href);url.searchParams.set('room-attempt',String(next));location.replace(url.href)}
 function fail(force=false){
  if(window.SXSXRoomReady&&!force)return;
  window.SXSXRoomReady=false;
  if(retryTimer!==null)return;
  if(embedded&&attempt<2){state('loading');retryTimer=setTimeout(()=>restart(attempt+1),400*(attempt+1));return;}
  state('error');
  const status=document.querySelector('[data-room-loading-status]');if(status)status.textContent='La scène 3D n’a pas pu démarrer.';
  const retry=document.getElementById('room-retry');if(retry)retry.hidden=false;
 }
 function ready(){
  if(retryTimer!==null){clearTimeout(retryTimer);retryTimer=null;}
  window.SXSXRoomReady=true;state('ready');notify('sxsx-room-ready');
 }
 state(window.SXSXRoomReady?'ready':'loading');
 const init=()=>{
  const retry=document.getElementById('room-retry');retry?.addEventListener('click',()=>restart(0));
  if(!embedded){const poster=document.querySelector('[data-room-poster]');if(poster)poster.src=poster.dataset.roomPoster;}
  if(window.SXSXRoomReady)ready();else if(document.documentElement.dataset.roomState==='error')fail();else state('loading');
 };
 if(document.readyState==='loading')document.addEventListener('DOMContentLoaded',init,{once:true});else init();
 addEventListener('message',e=>{if(e.origin!==location.origin||e.source!==parent)return;if(e.data?.type==='sxsx-room-visibility'){window.SXSXRoomVisible=e.data.visible===true;document.dispatchEvent(new Event('room-visibility'))}});
 document.addEventListener('room-ready',ready);
 document.addEventListener('room-error',()=>fail());
 addEventListener('error',event=>{if(event.target?.tagName==='SCRIPT'||event.error)fail()},{capture:true});
 addEventListener('unhandledrejection',()=>fail());
 document.addEventListener('webglcontextlost',()=>fail(true),true);
 document.addEventListener('click',e=>{const link=e.target.closest('[data-room-action]');if(!link||parent===window)return;e.preventDefault();notify('sxsx-room-navigate',{action:link.dataset.roomAction})});
})();
