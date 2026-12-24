(()=>{const root=document.documentElement;
const sync=()=>{const d=root.classList.contains('dark');document.querySelectorAll('[data-theme-toggle]').forEach(b=>{b.setAttribute('aria-pressed',d);b.title=d?'Switch to light theme':'Switch to dark theme';b.setAttribute('aria-label',d?'Switch to light theme':'Switch to dark theme')})};
document.addEventListener('click',e=>{if(!e.target.closest('[data-theme-toggle]'))return;const d=root.classList.toggle('dark');try{localStorage.setItem('theme',d?'dark':'light')}catch{}sync()});sync()})();
