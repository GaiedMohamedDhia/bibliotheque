document.addEventListener('DOMContentLoaded',()=>{
  if(window.lucide) lucide.createIcons();
  const body=document.body;
  document.querySelector('[data-sidebar-toggle]')?.addEventListener('click',()=>body.classList.toggle('sidebar-open'));
  document.querySelector('[data-sidebar-close]')?.addEventListener('click',()=>body.classList.remove('sidebar-open'));
  document.querySelector('[data-theme-toggle]')?.addEventListener('click',()=>{const next=document.documentElement.dataset.theme==='dark'?'light':'dark';document.documentElement.dataset.theme=next;localStorage.setItem('bibliotheque-theme',next);document.dispatchEvent(new CustomEvent('themechange'));});
  const dateEl=document.querySelector('#current-date');if(dateEl) dateEl.textContent=new Intl.DateTimeFormat('fr-FR',{weekday:'short',day:'numeric',month:'long'}).format(new Date());
  document.querySelectorAll('[data-toast-close]').forEach(b=>b.addEventListener('click',()=>b.closest('.toast').remove()));
  document.querySelectorAll('.toast').forEach(t=>setTimeout(()=>t.remove(),5500));
  document.querySelectorAll('[data-search-table]').forEach(input=>input.addEventListener('input',()=>{const q=input.value.toLocaleLowerCase('fr');const table=document.querySelector(input.dataset.searchTable);table?.querySelectorAll('tbody tr').forEach(row=>row.hidden=!row.textContent.toLocaleLowerCase('fr').includes(q));}));
  const dialog=document.querySelector('#confirm-dialog');let pendingForm=null;
  document.querySelectorAll('form[data-confirm]').forEach(form=>form.addEventListener('submit',e=>{if(form.dataset.confirmed)return;e.preventDefault();pendingForm=form;const message=form.dataset.confirm;if(message)document.querySelector('#confirm-message').textContent=message;dialog.showModal();}));
  dialog?.addEventListener('close',()=>{if(dialog.returnValue==='confirm'&&pendingForm){pendingForm.dataset.confirmed='true';pendingForm.requestSubmit();}pendingForm=null;});
  document.querySelectorAll('form:not([data-confirm])').forEach(form=>form.addEventListener('submit',()=>{const button=form.querySelector('button[type=submit]');if(button){button.disabled=true;button.dataset.label=button.innerHTML;button.innerHTML='<span>Enregistrement…</span>';}}));
});
