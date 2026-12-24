document.addEventListener('click',e=>{
document.querySelectorAll('details[data-menu][open]').forEach(d=>{if(!d.contains(e.target))d.open=false});
const p=e.target.closest('[data-password]');if(p){const i=document.getElementById(p.dataset.password),show=i.type==='password';i.type=show?'text':'password';p.setAttribute('aria-label',show?'Hide password':'Show password');p.textContent=show?'Hide':'Show'}
const o=e.target.closest('[data-open]');if(o){const d=document.getElementById(o.dataset.open);if(d&&!d.open){d.addEventListener('close',()=>{(o.getClientRects().length?o:document.querySelector('header input[type=search]'))?.focus()},{once:true});d.showModal();d.querySelector('[autofocus],input,button')?.focus()}}
if(e.target.matches('dialog'))e.target.close()});
document.addEventListener('keydown',e=>{const d=e.key==='Escape'&&document.querySelector('dialog[open]');if(d){e.preventDefault();d.close()}});
document.addEventListener('keydown',e=>{if(e.key==='Escape')document.querySelectorAll('details[data-menu][open]').forEach(d=>{d.open=false;d.querySelector('summary').focus()})});
document.addEventListener('focusin',e=>document.querySelectorAll('details[data-menu][open]').forEach(d=>{if(!d.contains(e.target))d.open=false}));
matchMedia('(min-width:48rem)').addEventListener('change',()=>document.getElementById('search-dialog')?.close());
document.querySelector('[data-demo-form]')?.addEventListener('input',e=>{e.target.removeAttribute('aria-invalid');const m=document.getElementById(e.target.id+'-error');if(m)m.hidden=true});
/* UI demo only: shows validation states, never submits. Remove when wiring authentication. */
document.querySelector('[data-demo-form]')?.addEventListener('submit',e=>{e.preventDefault();
e.target.querySelectorAll('[required]').forEach(i=>{const bad=!i.value.trim();i.setAttribute('aria-invalid',bad);document.getElementById(i.id+'-error').hidden=!bad});
e.target.querySelector('[aria-invalid=true]')?.focus()});
