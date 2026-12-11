(() => {
  const $ = (s, r = document) => r.querySelector(s), $$ = (s, r = document) => [...r.querySelectorAll(s)];
  const store = { get: k => { try { return localStorage.getItem(k); } catch { return null; } },
                  set: (k, v) => { try { localStorage.setItem(k, v); } catch {} } };

  // Tabs (remembered, so a save does not throw you back to the first tab)
  const tabs = $$('.tab');
  function show(name) {
    if (!$('#panel-' + name)) name = 'sales';
    tabs.forEach(t => t.classList.toggle('active', t.dataset.tab === name));
    $$('.panel').forEach(p => p.hidden = p.id !== 'panel-' + name);
    store.set('tab', name); history.replaceState(null, '', '#' + name);
  }
  tabs.forEach(t => t.addEventListener('click', () => show(t.dataset.tab)));
  if (tabs.length) show(location.hash.slice(1) || store.get('tab') || 'sales');

  // Toasts fade out by themselves; click to dismiss
  $$('.toast').forEach(t => {
    const close = () => { t.classList.add('out'); setTimeout(() => t.remove(), 300); };
    t.addEventListener('click', close); setTimeout(close, t.classList.contains('err') ? 7000 : 3500);
  });

  // Count-up numbers on the dashboard
  $$('[data-count]').forEach(el => {
    const end = +el.dataset.count || 0, t0 = performance.now();
    const fmt = n => Math.round(n).toLocaleString();
    el.textContent = fmt(0);
    (function tick(now) {
      const p = Math.min(1, (now - t0) / 700); el.textContent = fmt(end * (1 - Math.pow(1 - p, 3)));
      if (p < 1) requestAnimationFrame(tick);
    })(t0);
  });

  // Live search
  $$('[data-filter]').forEach(box => box.addEventListener('input', applyFilters));
  const owing = $('#owing-only'); if (owing) owing.addEventListener('change', applyFilters);
  function applyFilters() {
    $$('[data-filter]').forEach(box => {
      const q = box.value.trim().toLowerCase(), list = $(box.dataset.filter);
      $$('.row', list).forEach(r => {
        const hide = (q && !r.dataset.search.includes(q)) ||
                     (list.id === 'cust-list' && owing && owing.checked && !+r.dataset.due);
        r.hidden = hide;
      });
    });
  }
  document.addEventListener('keydown', e => {
    if (e.key === '/' && !/INPUT|SELECT|TEXTAREA/.test(document.activeElement.tagName)) {
      const box = $('.panel:not([hidden]) .search'); if (box) { e.preventDefault(); box.focus(); }
    }
  });

  // Sale form: live total, stock limit, credit hint
  const sale = $('#sale');
  if (sale) {
    const product = $('#s-product'), qty = $('#s-qty'), cust = $('#s-customer'), credit = $('#s-credit'),
          hint = $('#s-hint'), total = $('#s-total'), submit = $('#s-submit');
    const update = () => {
      const opt = product.selectedOptions[0], price = opt ? +opt.dataset.price : 0, stock = opt ? +opt.dataset.stock : 0,
            q = Math.max(0, parseInt(qty.value) || 0);
      total.textContent = (price * q).toLocaleString();
      let msg = '';
      if (!opt) msg = 'Add a product in the Stock tab first.';
      else if (q > stock) msg = `Only ${stock} left in stock.`;
      else if (credit.checked && !cust.value) msg = 'Choose a customer for a credit sale.';
      hint.hidden = !msg; hint.textContent = msg; submit.disabled = !!msg || q < 1;
    };
    $$('[data-step]').forEach(b => b.addEventListener('click', () => {
      qty.value = Math.max(1, (parseInt(qty.value) || 0) + +b.dataset.step); update();
    }));
    [product, qty, cust, credit].forEach(el => el.addEventListener('input', update));
    cust.addEventListener('change', () => { if (cust.value && !credit.checked) {} });
    update();
  }

  // Dialogs
  $$('[data-close]').forEach(b => b.addEventListener('click', () => b.closest('dialog').close()));
  $$('dialog').forEach(d => d.addEventListener('click', e => { if (e.target === d) d.close(); }));
  const pay = $('#pay-dialog');
  $$('[data-pay]').forEach(b => b.addEventListener('click', () => {
    $('#pay-id').value = b.dataset.id; $('#pay-who').textContent = `${b.dataset.name} owes Rs ${(+b.dataset.due).toLocaleString()}`;
    const a = $('#pay-amount'); a.max = b.dataset.due; a.value = ''; pay.dataset.due = b.dataset.due; pay.showModal(); a.focus();
  }));
  $$('[data-pay-fill]').forEach(b => b.addEventListener('click', () => {
    const due = +pay.dataset.due; $('#pay-amount').value = b.dataset.payFill === 'full' ? due : Math.max(1, Math.floor(due / 2));
  }));
  const confirmBox = $('#confirm-dialog'); let pending = null;
  $$('form[data-confirm]').forEach(f => f.addEventListener('submit', e => {
    e.preventDefault(); pending = f; $('#confirm-text').textContent = f.dataset.confirm; confirmBox.showModal();
  }));
  const yes = $('#confirm-yes'); if (yes) yes.addEventListener('click', () => { confirmBox.close(); if (pending) { pending.removeAttribute('data-confirm'); pending.submit(); } });

  // Login: show / hide password
  $$('[data-toggle-pw]').forEach(b => b.addEventListener('click', () => {
    const i = $('#pw'); const show = i.type === 'password'; i.type = show ? 'text' : 'password'; b.textContent = show ? 'Hide' : 'Show';
  }));
})();
