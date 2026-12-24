(()=>{const root=document.documentElement,body=document.body,side=document.getElementById('sidebar');if(!side)return;
const desk=matchMedia('(min-width:64rem)'),toggle=document.querySelector('[data-sidebar-toggle]'),shell=document.querySelector('.shell');
const open=()=>body.classList.contains('nav-open');
const sync=()=>toggle.setAttribute('aria-expanded',desk.matches?!root.classList.contains('sb-collapsed'):open());
const set=(on,refocus=true)=>{const was=open();body.classList.toggle('nav-open',on);shell.inert=on;
if(on){side.setAttribute('role','dialog');side.setAttribute('aria-modal','true');side.querySelector('[data-sidebar-close]').focus()}
else{side.removeAttribute('role');side.removeAttribute('aria-modal');if(was&&refocus)toggle.focus()}sync()};
document.addEventListener('click',e=>{if(e.target.closest('[data-sidebar-toggle]')){if(desk.matches){const c=root.classList.toggle('sb-collapsed');try{localStorage.setItem('sidebar',c?'1':'')}catch{}sync()}else set(!open())}else if(e.target.closest('[data-sidebar-close]'))set(false)});
const items=()=>[...side.querySelectorAll('a[href],button:not([disabled])')].filter(el=>el.getClientRects().length);
document.addEventListener('keydown',e=>{if(!open())return;
if(e.key==='Escape'){e.preventDefault();set(false)}
else if(e.key==='Tab'){const f=items(),i=f.indexOf(document.activeElement);e.preventDefault();f[i<0?0:(i+(e.shiftKey?-1:1)+f.length)%f.length].focus()}});
document.addEventListener('focusin',e=>{if(open()&&!side.contains(e.target))items()[0].focus()});
let inSide=false;document.addEventListener('focusin',e=>inSide=side.contains(e.target));
desk.addEventListener('change',()=>{const move=open()||inSide;set(false,false);if(move)toggle.focus()});sync()})();
