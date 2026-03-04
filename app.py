/* ==========================================
   サイゼリヤ セルフオーダー - app.js v6
   ========================================== */

var state = {
  personCount: 1, tableNumber: null, modalPersonCount: 1,
  numInput: '', orderQty: 1, foundItem: null, foundItemOpts: [],
  menuData: null, inlineCat: null,
  // お持ち帰り
  toNumInput: '', toOrderQty: 1, toFoundItem: null, toFoundItemOpts: [], toInlineCat: null,
  // カスタマイズモーダル
  customIsTakeout: false, customQty: 1, customSelected: [],
  // スタッフ：店内状態
  staffCongestion: 'low', staffKitchenWait: 10,
};

// ==========================================
// Screen navigation
// ==========================================
function showScreen(id) {
  document.querySelectorAll('.screen').forEach(function(s){ s.classList.remove('active'); });
  var el = document.getElementById(id);
  if (el) el.classList.add('active');
  if (id === 'screen-cart')    loadCart();
  if (id === 'screen-history') loadHistoryAndCache();
  if (id === 'screen-order')   ensureInlineMenu();
  if (id === 'screen-takeout') ensureTakeoutMenu();
  if (id === 'screen-status')  loadStoreStatus();
}

// ==========================================
// Table setup
// ==========================================
function changePersonCount(d) {
  state.personCount = Math.max(1, Math.min(20, state.personCount + d));
  document.getElementById('person-count').textContent = state.personCount;
}
function submitTable() {
  var tbl = document.getElementById('table-number').value;
  if (!tbl || parseInt(tbl) < 1) { showToast('⚠️ テーブル番号を入力してください'); return; }
  apiPost('/api/table', { table_number: tbl, person_count: state.personCount })
    .then(function(d) {
      if (d.ok) {
        state.tableNumber = d.table.table_number;
        state.personCount = d.table.person_count;
        setTableChips(d.table.table_number, d.table.person_count);
        showScreen('screen-order');
      } else showToast('⚠️ ' + d.error);
    });
}
function setTableChips(tableNo, personCnt) {
  document.getElementById('hdr-table').textContent  = 'テーブル: ' + tableNo + '番';
  document.getElementById('hdr-person').textContent = '人数: ' + personCnt + '名 ✎';
  var el = document.getElementById('hdr-table-to');
  if (el) el.textContent = 'テーブル: ' + tableNo + '番';
}

// ==========================================
// Person count modal
// ==========================================
function openPersonModal() {
  state.modalPersonCount = state.personCount;
  document.getElementById('modal-person-count').textContent = state.modalPersonCount;
  document.getElementById('modal-person').classList.remove('hidden');
}
function changePersonInModal(d) {
  state.modalPersonCount = Math.max(1, Math.min(20, state.modalPersonCount + d));
  document.getElementById('modal-person-count').textContent = state.modalPersonCount;
}
function closePersonModal(evt) {
  if (evt && evt.target !== document.getElementById('modal-person')) return;
  document.getElementById('modal-person').classList.add('hidden');
}
function savePersonCount() {
  state.personCount = state.modalPersonCount;
  var tableNo = state.tableNumber || document.getElementById('hdr-table').textContent.replace(/[^0-9]/g,'');
  if (tableNo) apiPost('/api/table', { table_number: tableNo, person_count: state.personCount });
  setTableChips(tableNo || '-', state.personCount);
  document.getElementById('modal-person').classList.add('hidden');
  showToast('👥 人数を ' + state.personCount + ' 名に変更しました');
}

// ==========================================
// Numpad（注文画面）
// ==========================================
function numKey(d) {
  if (state.numInput.length >= 4) return;
  state.numInput += d; updateNumDisplay();
}
function numClear() { state.numInput = ''; updateNumDisplay(); }
function numDel()   { state.numInput = state.numInput.slice(0,-1); updateNumDisplay(); }

function updateNumDisplay() {
  document.getElementById('num-value').textContent = state.numInput || '－';
  var found = document.getElementById('item-found');
  var notFound = document.getElementById('item-not-found');
  var addSec = document.getElementById('add-section');
  found.classList.add('hidden'); notFound.classList.add('hidden'); addSec.classList.add('hidden');
  state.foundItem = null; state.foundItemOpts = [];
  if (!state.numInput || state.numInput.length < 3) return;
  fetch('/api/menu/' + parseInt(state.numInput))
    .then(function(r){ return r.json(); })
    .then(function(d) {
      if (d.ok) {
        state.foundItem = d.item;
        state.foundItemOpts = d.customize_options || [];
        document.getElementById('item-name').textContent  = d.item.name;
        document.getElementById('item-price').textContent = '¥' + d.item.price.toLocaleString() + '（税込）';
        found.classList.remove('hidden');
        state.orderQty = 1;
        document.getElementById('order-qty').textContent = '1';
        addSec.classList.remove('hidden');
      } else { notFound.classList.remove('hidden'); }
    });
}
function changeOrderQty(d) {
  state.orderQty = Math.max(1, Math.min(20, state.orderQty + d));
  document.getElementById('order-qty').textContent = state.orderQty;
}

// ==========================================
// インラインメニュー（注文画面）
// ==========================================
function ensureInlineMenu() {
  if (state.menuData) { renderInlineMenu(state.menuData); return; }
  fetch('/api/menu').then(function(r){ return r.json(); }).then(function(d) {
    if (d.ok) { state.menuData = d; renderInlineMenu(d); }
  });
}
function renderInlineMenu(data) {
  var cats = Object.keys(data.categories);
  if (!state.inlineCat || cats.indexOf(state.inlineCat) === -1) state.inlineCat = cats[0];
  var tabsEl = document.getElementById('inline-cat-tabs');
  if (tabsEl) {
    tabsEl.innerHTML = cats.map(function(cat) {
      return '<button class="inline-cat-tab' + (cat === state.inlineCat ? ' active' : '') + '" ' +
        'onclick="switchInlineCat(\'' + esc(cat) + '\')">' + esc(cat) + '</button>';
    }).join('');
  }
  renderInlineCatItems(data.categories[state.inlineCat]);
}
function switchInlineCat(cat) {
  state.inlineCat = cat;
  document.querySelectorAll('#inline-cat-tabs .inline-cat-tab').forEach(function(btn) {
    btn.classList.toggle('active', btn.textContent === cat);
  });
  var listEl = document.getElementById('inline-menu-list');
  if (listEl) listEl.scrollTop = 0;
  if (state.menuData && state.menuData.categories[cat]) renderInlineCatItems(state.menuData.categories[cat]);
}
function renderInlineCatItems(items) {
  var listEl = document.getElementById('inline-menu-list');
  if (!listEl) return;
  listEl.innerHTML = items.map(function(item) {
    return '<div class="mi-row" onclick="setNumFromMenu(' + item.menu_no + ')">' +
      '<div class="mi-no">' + item.menu_no + '</div>' +
      '<div class="mi-info"><div class="mi-name">' + esc(item.name) + '</div>' +
        '<div class="mi-price">¥' + item.price.toLocaleString() + '</div></div>' +
      '<button class="mi-add" onclick="event.stopPropagation(); inlineQuickAdd(' + item.menu_no + ')">＋</button>' +
    '</div>';
  }).join('');
}
function setNumFromMenu(menuNo) { state.numInput = String(menuNo); updateNumDisplay(); }
function inlineQuickAdd(menuNo) {
  // カスタマイズ候補がある場合はモーダル経由
  fetch('/api/menu/' + menuNo).then(function(r){ return r.json(); }).then(function(d) {
    if (!d.ok) return;
    state.foundItem = d.item; state.foundItemOpts = d.customize_options || [];
    state.orderQty = 1;
    if (state.foundItemOpts.length > 0) {
      openCustomModal(false);
    } else {
      apiPost('/api/cart/add', { menu_no: menuNo, qty: 1 }).then(function(r) {
        if (r.ok) {
          showToast('✅ ' + d.item.name + ' を追加しました'); updateBadge(r.cart);
        }
      });
    }
  });
}

// ==========================================
// Cart
// ==========================================
function addToCart() {
  if (!state.foundItem) return;
  openCustomModal(false);
}
function loadCart() {
  fetch('/api/cart').then(function(r){ return r.json(); }).then(function(d) {
    if (d.ok) renderCart(d.cart, d.total);
  });
}
function renderCart(cart, total) {
  var empty = document.getElementById('cart-empty');
  var list  = document.getElementById('cart-list');
  var footer = document.getElementById('cart-footer');
  if (!cart || cart.length === 0) {
    empty.classList.remove('hidden'); list.innerHTML = ''; footer.classList.add('hidden'); return;
  }
  empty.classList.add('hidden'); footer.classList.remove('hidden');
  document.getElementById('cart-total').textContent = '¥' + total.toLocaleString();
  list.innerHTML = cart.map(function(item, idx) {
    var customHtml = item.customize
      ? '<div class="ci-custom">📝 ' + esc(item.customize) + '</div>' : '';
    return '<div class="cart-item">' +
      '<div class="ci-info">' +
        '<div class="ci-name">' + esc(item.name) + '</div>' + customHtml +
        '<div class="ci-price">¥' + item.price.toLocaleString() + ' × ' + item.qty +
          ' = ¥' + (item.price*item.qty).toLocaleString() + '</div>' +
      '</div>' +
      '<div class="ci-controls">' +
        '<button class="counter-btn sm" onclick="cartQty(' + idx + ',' + (item.qty-1) + ')">－</button>' +
        '<span class="ci-qty">' + item.qty + '</span>' +
        '<button class="counter-btn sm" onclick="cartQty(' + idx + ',' + (item.qty+1) + ')">＋</button>' +
        '<button class="btn-del" onclick="cartRemove(' + idx + ')">🗑</button>' +
      '</div>' +
    '</div>';
  }).join('');
}
function cartQty(idx, qty) {
  apiPost('/api/cart/update', { idx: idx, qty: qty })
    .then(function(d) { if (d.ok) { renderCart(d.cart, d.total); updateBadge(d.cart); } });
}
function cartRemove(idx) {
  apiPost('/api/cart/remove', { idx: idx })
    .then(function(d) { if (d.ok) { renderCart(d.cart, d.total); updateBadge(d.cart); } });
}
function confirmOrder(orderType) {
  apiPost('/api/order/confirm', { order_type: orderType || 'dine_in' })
    .then(function(d) {
      if (d.ok) {
        renderConfirmed(d.order); updateBadge([]); showScreen('screen-confirmed');
      } else showToast('⚠️ ' + d.error);
    });
}
function renderConfirmed(order) {
  var isTakeout = order.order_type === 'takeout';
  document.getElementById('confirmed-icon').textContent = isTakeout ? '🥡' : '✅';
  document.getElementById('confirmed-title').textContent = isTakeout
    ? 'お持ち帰りのご注文を承りました！' : 'ご注文を承りました！';
  document.getElementById('confirmed-detail').innerHTML =
    order.items.map(function(item) {
      var cu = item.customize ? '<span style="font-size:11px;color:#e67e22;margin-left:6px;">(' + esc(item.customize) + ')</span>' : '';
      return '<div class="conf-row"><span>' + esc(item.name) + cu + ' × ' + item.qty + '</span>' +
        '<span>¥' + (item.price*item.qty).toLocaleString() + '</span></div>';
    }).join('') +
    '<div class="conf-total"><span>合計（税込）</span>' +
      '<span class="conf-total-val">¥' + order.total.toLocaleString() + '</span></div>';
}

// ==========================================
// History
// ==========================================
var _historyCache = [];
function loadHistoryAndCache() {
  return fetch('/api/orders').then(function(r){ return r.json(); }).then(function(d) {
    if (d.ok) { _historyCache = d.orders; renderHistory(d.orders); }
    return d;
  });
}
function renderHistory(orders) {
  var empty = document.getElementById('history-empty');
  var list  = document.getElementById('history-list');
  if (!orders || orders.length === 0) { empty.classList.remove('hidden'); list.innerHTML = ''; return; }
  empty.classList.add('hidden');
  list.innerHTML = orders.map(function(o, i) {
    var badge = o.order_type === 'takeout' ? '<span style="font-size:11px;background:#fff3e0;color:#e67e22;padding:2px 8px;border-radius:10px;margin-left:8px;font-weight:800;">🥡 お持ち帰り</span>' : '';
    return '<div class="hcard">' +
      '<div class="hcard-hdr"><span class="hcard-time">🕐 ' + o.time + badge + '</span><span class="hcard-total">¥' + o.total.toLocaleString() + '</span></div>' +
      '<div class="hcard-items">' +
        o.items.map(function(item) {
          var cu = item.customize ? ' <span style="font-size:11px;color:#e67e22;">(' + esc(item.customize) + ')</span>' : '';
          return '<div class="hcard-row"><span>' + esc(item.name) + cu + ' × ' + item.qty + '</span>' +
            '<span>¥' + (item.price*item.qty).toLocaleString() + '</span></div>';
        }).join('') +
      '</div>' +
      '<button class="btn-reorder" onclick="reorder(' + i + ')">🔄 同じものをもう一度注文する</button>' +
    '</div>';
  }).join('');
}
function reorder(idx) {
  var order = _historyCache[idx]; if (!order) return;
  Promise.all(order.items.map(function(item) {
    return apiPost('/api/cart/add', { menu_no: item.menu_no, qty: item.qty, customize: item.customize || '' });
  })).then(function(results) {
    var last = results[results.length-1];
    if (last && last.ok) updateBadge(last.cart);
    showToast('✅ カートに追加しました'); showScreen('screen-cart');
  });
}

// ==========================================
// Customize Modal
// ==========================================
function openCustomModal(isTakeout) {
  state.customIsTakeout = isTakeout;
  var item = isTakeout ? state.toFoundItem : state.foundItem;
  var opts = isTakeout ? state.toFoundItemOpts : state.foundItemOpts;
  var qty  = isTakeout ? state.toOrderQty : state.orderQty;
  if (!item) return;

  state.customQty = qty;
  state.customSelected = [];
  document.getElementById('custom-item-name').textContent = item.name;
  document.getElementById('custom-qty').textContent = qty;
  document.getElementById('custom-free').value = '';

  // チップ描画
  var chipsEl = document.getElementById('custom-chips');
  var chipsSection = document.getElementById('custom-chips-section');
  if (opts && opts.length > 0) {
    chipsEl.innerHTML = opts.map(function(opt) {
      return '<button class="custom-chip" onclick="toggleCustomChip(this,\'' + esc(opt) + '\')">' + esc(opt) + '</button>';
    }).join('');
    chipsSection.style.display = '';
  } else {
    chipsEl.innerHTML = '';
    chipsSection.style.display = 'none';
  }

  // ボタン色
  var addBtn = document.getElementById('custom-add-btn');
  if (isTakeout) {
    addBtn.style.background = '#e67e22';
    addBtn.textContent = '🥡 お持ち帰りカートに追加';
  } else {
    addBtn.style.background = '';
    addBtn.textContent = '🛒 カートに追加';
  }

  document.getElementById('modal-custom').classList.remove('hidden');
}
function closeCustomModal(evt) {
  if (evt && evt.target !== document.getElementById('modal-custom')) return;
  document.getElementById('modal-custom').classList.add('hidden');
}
function toggleCustomChip(btn, val) {
  btn.classList.toggle('selected');
  if (btn.classList.contains('selected')) {
    if (state.customSelected.indexOf(val) === -1) state.customSelected.push(val);
  } else {
    state.customSelected = state.customSelected.filter(function(v){ return v !== val; });
  }
}
function changeCustomQty(d) {
  state.customQty = Math.max(1, Math.min(20, state.customQty + d));
  document.getElementById('custom-qty').textContent = state.customQty;
}
function addToCartWithCustom() {
  var item = state.customIsTakeout ? state.toFoundItem : state.foundItem;
  if (!item) return;
  var chips   = state.customSelected.slice();
  var freeVal = (document.getElementById('custom-free').value || '').trim();
  var customize = chips.join('・');
  if (freeVal) customize = customize ? customize + '・' + freeVal : freeVal;

  apiPost('/api/cart/add', { menu_no: item.menu_no, qty: state.customQty, customize: customize })
    .then(function(d) {
      if (d.ok) {
        var msg = customize ? item.name + '（' + customize + '）' : item.name;
        showToast((state.customIsTakeout ? '🥡 ' : '✅ ') + msg + ' をカートに追加しました');
        updateBadge(d.cart);
        document.getElementById('modal-custom').classList.add('hidden');
        if (state.customIsTakeout) toNumClear(); else numClear();
      } else showToast('⚠️ ' + d.error);
    });
}

// ==========================================
// Takeout Numpad
// ==========================================
function toNumKey(d) {
  if (state.toNumInput.length >= 4) return;
  state.toNumInput += d; updateToNumDisplay();
}
function toNumClear() { state.toNumInput = ''; updateToNumDisplay(); }
function toNumDel()   { state.toNumInput = state.toNumInput.slice(0,-1); updateToNumDisplay(); }

function updateToNumDisplay() {
  document.getElementById('to-num-value').textContent = state.toNumInput || '－';
  var found = document.getElementById('to-item-found');
  var notFound = document.getElementById('to-item-not-found');
  var addSec = document.getElementById('to-add-section');
  found.classList.add('hidden'); notFound.classList.add('hidden'); addSec.classList.add('hidden');
  state.toFoundItem = null; state.toFoundItemOpts = [];
  if (!state.toNumInput || state.toNumInput.length < 3) return;
  fetch('/api/menu/' + parseInt(state.toNumInput))
    .then(function(r){ return r.json(); })
    .then(function(d) {
      if (d.ok) {
        state.toFoundItem = d.item; state.toFoundItemOpts = d.customize_options || [];
        document.getElementById('to-item-name').textContent  = d.item.name;
        document.getElementById('to-item-price').textContent = '¥' + d.item.price.toLocaleString() + '（税込）';
        found.classList.remove('hidden');
        state.toOrderQty = 1;
        document.getElementById('to-order-qty').textContent = '1';
        addSec.classList.remove('hidden');
      } else { notFound.classList.remove('hidden'); }
    });
}
function changeToQty(d) {
  state.toOrderQty = Math.max(1, Math.min(20, state.toOrderQty + d));
  document.getElementById('to-order-qty').textContent = state.toOrderQty;
}

// ==========================================
// Takeout Inline Menu
// ==========================================
function ensureTakeoutMenu() {
  if (state.menuData) { renderTakeoutMenu(state.menuData); return; }
  fetch('/api/menu').then(function(r){ return r.json(); }).then(function(d) {
    if (d.ok) { state.menuData = d; renderTakeoutMenu(d); }
  });
}
function renderTakeoutMenu(data) {
  var cats = Object.keys(data.categories);
  if (!state.toInlineCat || cats.indexOf(state.toInlineCat) === -1) state.toInlineCat = cats[0];
  var tabsEl = document.getElementById('to-inline-cat-tabs');
  if (tabsEl) {
    tabsEl.innerHTML = cats.map(function(cat) {
      return '<button class="inline-cat-tab' + (cat === state.toInlineCat ? ' active' : '') + '" ' +
        'onclick="switchToInlineCat(\'' + esc(cat) + '\')">' + esc(cat) + '</button>';
    }).join('');
  }
  renderToInlineCatItems(data.categories[state.toInlineCat]);
}
function switchToInlineCat(cat) {
  state.toInlineCat = cat;
  document.querySelectorAll('#to-inline-cat-tabs .inline-cat-tab').forEach(function(btn) {
    btn.classList.toggle('active', btn.textContent === cat);
  });
  var listEl = document.getElementById('to-inline-menu-list');
  if (listEl) listEl.scrollTop = 0;
  if (state.menuData && state.menuData.categories[cat]) renderToInlineCatItems(state.menuData.categories[cat]);
}
function renderToInlineCatItems(items) {
  var listEl = document.getElementById('to-inline-menu-list');
  if (!listEl) return;
  listEl.innerHTML = items.map(function(item) {
    return '<div class="mi-row" onclick="toSetNumFromMenu(' + item.menu_no + ')">' +
      '<div class="mi-no">' + item.menu_no + '</div>' +
      '<div class="mi-info"><div class="mi-name">' + esc(item.name) + '</div>' +
        '<div class="mi-price">¥' + item.price.toLocaleString() + '</div></div>' +
      '<button class="mi-add" style="background:#e67e22;" onclick="event.stopPropagation(); toInlineQuickAdd(' + item.menu_no + ')">＋</button>' +
    '</div>';
  }).join('');
}
function toSetNumFromMenu(menuNo) { state.toNumInput = String(menuNo); updateToNumDisplay(); }
function toInlineQuickAdd(menuNo) {
  fetch('/api/menu/' + menuNo).then(function(r){ return r.json(); }).then(function(d) {
    if (!d.ok) return;
    state.toFoundItem = d.item; state.toFoundItemOpts = d.customize_options || [];
    state.toOrderQty = 1;
    if (state.toFoundItemOpts.length > 0) {
      openCustomModal(true);
    } else {
      apiPost('/api/cart/add', { menu_no: menuNo, qty: 1 }).then(function(r) {
        if (r.ok) { showToast('🥡 ' + d.item.name + ' をカートに追加しました'); updateBadge(r.cart); }
      });
    }
  });
}

// ==========================================
// Store Status（顧客向け）
// ==========================================
function loadStoreStatus() {
  fetch('/api/store-status').then(function(r){ return r.json(); }).then(function(d) {
    if (!d.ok) return;
    renderStoreStatus(d);
  });
}
function renderStoreStatus(d) {
  var c = d.congestion;
  var labels = { low: ['🟢','空いています','st-low'], mid: ['🟡','やや混雑しています','st-mid'], high: ['🔴','混雑しています','st-high'] };
  var info = labels[c] || labels.low;
  var card = document.getElementById('st-congestion-card');
  card.className = 'st-banner ' + info[2];
  document.getElementById('st-congestion-icon').textContent = info[0];
  document.getElementById('st-congestion-text').textContent  = info[1];

  var wait = d.kitchen_wait || 10;
  document.getElementById('st-wait-num').textContent = wait;
  var pct  = Math.min(100, (wait / 30) * 100);
  var bar  = document.getElementById('st-wait-bar');
  bar.style.width = pct + '%';
  bar.className   = 'st-bar-fill ' + (c === 'high' ? 'st-bar-high' : c === 'mid' ? 'st-bar-mid' : 'st-bar-low');

  // 席・お持ち帰り
  var seatsMap     = { low: 'あり',       mid: 'やや少ない',  high: '少ない' };
  var takeoutMap   = { low: '短め',       mid: '普通',       high: 'やや長め' };
  document.getElementById('st-seats').textContent       = seatsMap[c] || 'あり';
  document.getElementById('st-takeout-wait').textContent = takeoutMap[c] || '短め';

  // スタッフノート
  var noteCard = document.getElementById('st-note-card');
  var noteText = document.getElementById('st-note-text');
  if (d.note) {
    noteText.textContent = d.note;
    noteCard.style.display = '';
  } else {
    noteCard.style.display = 'none';
  }

  var upd = document.getElementById('st-updated');
  if (upd) upd.textContent = '更新: ' + (d.updated_at || '起動時');
}

// ==========================================
// Staff call / Payment
// ==========================================
function doCallStaff() {
  apiPost('/api/call-staff', {}).then(function() {
    document.getElementById('call-idle').classList.add('hidden');
    document.getElementById('call-active').classList.remove('hidden');
    playSound('bell');
  });
}
function cancelCall() {
  document.getElementById('call-idle').classList.remove('hidden');
  document.getElementById('call-active').classList.add('hidden');
}
function showPayment() {
  apiPost('/api/payment-request', {}).then(function(d) {
    if (d.ok) document.getElementById('pay-total').textContent = '¥' + d.grand_total.toLocaleString();
    document.getElementById('pay-idle').classList.remove('hidden');
    document.getElementById('pay-done').classList.add('hidden');
    showScreen('screen-payment');
  });
}
function doRequestPayment() {
  var tableText  = document.getElementById('hdr-table').textContent.replace('テーブル: ','').trim();
  var personText = document.getElementById('hdr-person').textContent.replace('人数: ','').replace(' ✎','').trim();
  var totalText  = document.getElementById('pay-total').textContent;
  document.getElementById('pay-done-table').textContent  = tableText;
  document.getElementById('pay-done-person').textContent = personText;
  document.getElementById('pay-done-total').textContent  = totalText;
  document.getElementById('pay-idle').classList.add('hidden');
  document.getElementById('pay-done').classList.remove('hidden');
  playSound('cash');
}
function svcTap(type) { playSound(type); }

// ==========================================
// Badge
// ==========================================
function updateBadge(cart) {
  var count = cart ? cart.reduce(function(s,c){ return s+c.qty; }, 0) : 0;
  ['badge1','badge2','badge3','badge4','badge5','badge6'].forEach(function(id) {
    var el = document.getElementById(id);
    if (el) { el.textContent = count; el.style.display = count > 0 ? 'flex' : 'none'; }
  });
}

// ==========================================
// Web Audio
// ==========================================
var _audioCtx = null;
function getAudioCtx() {
  if (!_audioCtx) _audioCtx = new (window.AudioContext || window.webkitAudioContext)();
  return _audioCtx;
}
function playSound(type) {
  try {
    var ctx = getAudioCtx();
    if (type === 'bell' || type === 'call') playBell(ctx);
    else if (type === 'cash' || type === 'payment') playCash(ctx);
    else if (type === 'water') playWater(ctx);
    else if (type === 'drink') playDrink(ctx);
  } catch(e) {}
}
function playBell(ctx) {
  var t = ctx.currentTime;
  [523,659,784,1047].forEach(function(freq,i) {
    var osc = ctx.createOscillator(), gain = ctx.createGain();
    osc.connect(gain); gain.connect(ctx.destination);
    osc.type = 'sine'; osc.frequency.setValueAtTime(freq, t+i*.12);
    gain.gain.setValueAtTime(0, t+i*.12);
    gain.gain.linearRampToValueAtTime(.28, t+i*.12+.01);
    gain.gain.exponentialRampToValueAtTime(.001, t+i*.12+.8);
    osc.start(t+i*.12); osc.stop(t+i*.12+.85);
  });
}
function playCash(ctx) {
  var t = ctx.currentTime;
  [[880,0],[1109,.15]].forEach(function(p) {
    var osc = ctx.createOscillator(), gain = ctx.createGain();
    osc.connect(gain); gain.connect(ctx.destination);
    osc.type = 'square'; osc.frequency.setValueAtTime(p[0], t+p[1]);
    gain.gain.setValueAtTime(.15, t+p[1]);
    gain.gain.exponentialRampToValueAtTime(.001, t+p[1]+.18);
    osc.start(t+p[1]); osc.stop(t+p[1]+.2);
  });
}
function playWater(ctx) {
  var size = ctx.sampleRate*.6, buf = ctx.createBuffer(1,size,ctx.sampleRate), data = buf.getChannelData(0);
  for(var i=0;i<size;i++) data[i]=(Math.random()*2-1)*.18;
  var src=ctx.createBufferSource(),f=ctx.createBiquadFilter(),g=ctx.createGain();
  src.buffer=buf; f.type='bandpass'; f.frequency.value=2000; f.Q.value=.5;
  src.connect(f); f.connect(g); g.connect(ctx.destination);
  g.gain.setValueAtTime(1,ctx.currentTime); g.gain.exponentialRampToValueAtTime(.001,ctx.currentTime+.55);
  src.start(); src.stop(ctx.currentTime+.6);
}
function playDrink(ctx) {
  var t=ctx.currentTime;
  for(var i=0;i<6;i++){(function(i){
    var d=i*.08+Math.random()*.04, osc=ctx.createOscillator(), g=ctx.createGain();
    osc.connect(g); g.connect(ctx.destination); osc.type='sine';
    osc.frequency.setValueAtTime(300+Math.random()*200,t+d);
    osc.frequency.exponentialRampToValueAtTime(150,t+d+.15);
    g.gain.setValueAtTime(.22,t+d); g.gain.exponentialRampToValueAtTime(.001,t+d+.18);
    osc.start(t+d); osc.stop(t+d+.2);
  })(i);}
}

// ==========================================
// 効果音（タップ）
// ==========================================
var _sfxCtx = null;
function getSfxCtx() {
  if (!_sfxCtx) _sfxCtx = new (window.AudioContext || window.webkitAudioContext)();
  if (_sfxCtx.state === 'suspended') _sfxCtx.resume();
  return _sfxCtx;
}
function sfx(type) {
  try {
    var ctx = getSfxCtx(); var t = ctx.currentTime;
    if (type === 'num') {
      var o=ctx.createOscillator(), g=ctx.createGain(); o.connect(g); g.connect(ctx.destination);
      o.type='square'; o.frequency.setValueAtTime(660,t); g.gain.setValueAtTime(.07,t);
      g.gain.exponentialRampToValueAtTime(.001,t+.05); o.start(t); o.stop(t+.06);
    } else if (type === 'back') {
      var o=ctx.createOscillator(), g=ctx.createGain(); o.connect(g); g.connect(ctx.destination);
      o.type='sine'; o.frequency.setValueAtTime(660,t); o.frequency.exponentialRampToValueAtTime(330,t+.12);
      g.gain.setValueAtTime(.1,t); g.gain.exponentialRampToValueAtTime(.001,t+.13); o.start(t); o.stop(t+.14);
    } else if (type === 'add') {
      [660,880].forEach(function(f,i){ var o=ctx.createOscillator(), g=ctx.createGain(); o.connect(g); g.connect(ctx.destination);
        o.type='sine'; o.frequency.setValueAtTime(f,t+i*.08); g.gain.setValueAtTime(.2,t+i*.08);
        g.gain.exponentialRampToValueAtTime(.001,t+i*.08+.16); o.start(t+i*.08); o.stop(t+i*.08+.18); });
    } else {
      var o=ctx.createOscillator(), g=ctx.createGain(); o.connect(g); g.connect(ctx.destination);
      o.type='sine'; o.frequency.setValueAtTime(880,t); o.frequency.exponentialRampToValueAtTime(440,t+.06);
      g.gain.setValueAtTime(.15,t); g.gain.exponentialRampToValueAtTime(.001,t+.09); o.start(t); o.stop(t+.1);
    }
  } catch(e) {}
}
(function attachSfx() {
  document.addEventListener('pointerdown', function(e) {
    var el = e.target;
    var depth = 0;
    while (el && depth < 4) {
      if (el.tagName === 'BUTTON' || el.classList.contains('mi-row') || el.classList.contains('svc-card')) {
        var cls = el.className || '';
        if (cls.indexOf('nk') !== -1)            sfx('num');
        else if (cls.indexOf('btn-back') !== -1) sfx('back');
        else if (cls.indexOf('mi-add') !== -1)   sfx('add');
        else if (cls.indexOf('btn-green') !== -1 || cls.indexOf('mi-add') !== -1) sfx('add');
        else                                      sfx('tap');
        break;
      }
      el = el.parentElement; depth++;
    }
  }, { passive: true });
})();

// ==========================================
// Helpers
// ==========================================
function apiPost(url, body) {
  return fetch(url, { method:'POST', headers:{'Content-Type':'application/json'}, body:JSON.stringify(body) })
    .then(function(r){ return r.json(); });
}
function esc(str) {
  return String(str).replace(/&/g,'&amp;').replace(/</g,'&lt;').replace(/>/g,'&gt;').replace(/"/g,'&quot;');
}
function showToast(msg) {
  var el = document.getElementById('toast');
  el.textContent = msg; el.classList.remove('hidden');
  clearTimeout(el._t);
  el._t = setTimeout(function(){ el.classList.add('hidden'); }, 2200);
}

// ==========================================
// Init
// ==========================================
(function init() {
  fetch('/api/table').then(function(r){ return r.json(); }).then(function(d) {
    if (d.table_number) { state.tableNumber = d.table_number; state.personCount = d.person_count;
      setTableChips(d.table_number, d.person_count); }
  });
  fetch('/api/cart').then(function(r){ return r.json(); }).then(function(d) {
    if (d.ok) updateBadge(d.cart);
  });
  fetch('/api/menu').then(function(r){ return r.json(); }).then(function(d) {
    if (d.ok) state.menuData = d;
  });
})();

// ==========================================
// Staff Panel
// ==========================================
function onLogoClick() {
  var code = (state.numInput || '').trim();
  if (!code) {
    var el = document.getElementById('table-number');
    code = el ? (el.value || '').trim() : '';
  }
  if (code === '0427') {
    openStaffPanel();
  } else {
    var btn = document.getElementById('staff-logo-btn');
    if (!btn) return;
    var n=0, t=setInterval(function(){
      btn.style.opacity=(n%2===0)?'0.15':'1'; n++;
      if(n>=8){ clearInterval(t); btn.style.opacity='1'; }
    },100);
  }
}
function openStaffPanel() {
  document.getElementById('staff-overlay').style.display = 'flex';
  loadStaffPriceList(); loadCatSelectOptions();
  // スタッフ店内状態ペインを現在値に同期
  fetch('/api/store-status').then(function(r){ return r.json(); }).then(function(d) {
    if (!d.ok) return;
    state.staffCongestion = d.congestion; state.staffKitchenWait = d.kitchen_wait;
    selectCongestion(d.congestion);
    document.getElementById('st-wait-mgmt').textContent = d.kitchen_wait;
    document.getElementById('st-note-input').value = d.note || '';
  });
}
function closeStaffPanel() { document.getElementById('staff-overlay').style.display = 'none'; }
function staffOverlayBg(e) { if (e.target === document.getElementById('staff-overlay')) closeStaffPanel(); }

function switchStaffTab(tab) {
  ['price','add','cat','custom','status'].forEach(function(t) {
    var pane = document.getElementById('staff-pane-' + t);
    var btn  = document.getElementById('stab-' + t);
    if (pane) pane.style.display = (t === tab) ? 'block' : 'none';
    if (btn) btn.className = 'stab' + (t === tab ? ' active-stab' : '');
  });
  if (tab === 'cat')    loadStaffCatPane();
  if (tab === 'add')    loadCatSelectOptions();
  if (tab === 'custom') document.getElementById('custom-mgmt-area').style.display = 'none';
}

// ---- 価格変更 ----
function loadStaffPriceList() {
  var listEl = document.getElementById('staff-price-list');
  listEl.innerHTML = '<p style="color:#999;text-align:center;padding:20px;">読み込み中…</p>';
  fetch('/api/menu').then(function(r){ return r.json(); }).then(function(d) {
    if (!d.ok) { listEl.innerHTML = '<p style="color:red;padding:16px;">取得失敗</p>'; return; }
    var html = '';
    Object.keys(d.categories).forEach(function(cat) {
      html += '<div style="font-size:11px;font-weight:900;color:#999;padding:10px 0 4px;letter-spacing:.08em;border-top:1px solid #f0f0f0;margin-top:4px;">' + esc(cat) + '</div>';
      d.categories[cat].forEach(function(item) {
        html += '<div style="display:flex;align-items:center;gap:8px;background:#f5f5f5;border-radius:10px;padding:10px 12px;margin-bottom:6px;">' +
          '<div style="background:var(--red);color:#fff;font-size:11px;font-weight:900;min-width:42px;height:28px;border-radius:6px;display:flex;align-items:center;justify-content:center;flex-shrink:0;">' + item.menu_no + '</div>' +
          '<div style="flex:1;min-width:0;font-size:13px;font-weight:800;white-space:nowrap;overflow:hidden;text-overflow:ellipsis;">' + esc(item.name) + '</div>' +
          '<input type="number" id="spr-' + item.menu_no + '" value="' + item.price + '" min="1" style="width:78px;padding:6px 8px;border:2px solid #e0e0e0;border-radius:8px;font-size:14px;font-weight:800;text-align:right;font-family:inherit;outline:none;">' +
          '<button onclick="staffSavePrice(' + item.menu_no + ')" style="padding:6px 11px;background:var(--green);color:#fff;border:none;border-radius:8px;font-size:12px;font-weight:800;font-family:inherit;cursor:pointer;">保存</button>' +
          '<button onclick="staffDeleteItem(' + item.menu_no + ',\'' + esc(item.name) + '\')" style="padding:6px 10px;background:#e74c3c;color:#fff;border:none;border-radius:8px;font-size:12px;font-weight:800;font-family:inherit;cursor:pointer;">削除</button>' +
        '</div>';
      });
    });
    listEl.innerHTML = html; state.menuData = d;
  });
}
function staffSavePrice(menuNo) {
  var input = document.getElementById('spr-' + menuNo);
  var price = input ? parseInt(input.value) : 0;
  if (!price || price < 1) { showToast('⚠️ 正しい価格を入力してください'); return; }
  apiPost('/api/staff/update-price', { menu_no: menuNo, price: price }).then(function(d) {
    if (d.ok) { showToast('✅ 価格を ¥' + price.toLocaleString() + ' に変更しました'); }
    else showToast('⚠️ ' + (d.error || '更新失敗'));
  });
}
function staffDeleteItem(menuNo, name) {
  if (!confirm('「' + name + '」を削除しますか？')) return;
  apiPost('/api/staff/delete-item', { menu_no: menuNo }).then(function(d) {
    if (d.ok) { showToast('🗑️「' + name + '」を削除しました'); state.menuData = null; loadStaffPriceList(); }
    else showToast('⚠️ ' + (d.error || '削除失敗'));
  });
}

// ---- メニュー追加 ----
function staffAddItem() {
  var name  = (document.getElementById('new-item-name').value  || '').trim();
  var cat   = (document.getElementById('new-item-cat').value   || '').trim();
  var price = parseInt(document.getElementById('new-item-price').value || '0');
  if (!name)  { showToast('⚠️ 商品名を入力してください');  return; }
  if (!cat)   { showToast('⚠️ カテゴリを選択してください'); return; }
  if (!price) { showToast('⚠️ 正しい価格を入力してください'); return; }
  apiPost('/api/staff/add-item', { name: name, category: cat, price: price }).then(function(d) {
    if (d.ok) {
      showToast('✅「' + name + '」を追加しました（番号:' + d.menu_no + '）');
      document.getElementById('new-item-name').value = '';
      document.getElementById('new-item-cat').value  = '';
      document.getElementById('new-item-price').value= '';
      state.menuData = null; loadStaffPriceList();
    } else showToast('⚠️ ' + (d.error || '追加失敗'));
  });
}

// ---- カテゴリ追加 ----
function loadStaffCatPane() {
  fetch('/api/categories').then(function(r){ return r.json(); }).then(function(d) {
    if (!d.ok) return;
    var el = document.getElementById('staff-cat-list');
    if (!el) return;
    el.innerHTML = d.categories.map(function(c) {
      return '<span style="background:#f0f0f0;border:1.5px solid #ddd;border-radius:20px;padding:5px 14px;font-size:13px;font-weight:700;color:#444;">' + esc(c) + '</span>';
    }).join('');
  });
}
function loadCatSelectOptions() {
  fetch('/api/categories').then(function(r){ return r.json(); }).then(function(d) {
    if (!d.ok) return;
    var sel = document.getElementById('new-item-cat');
    if (!sel) return;
    sel.innerHTML = '<option value="">選択してください</option>' +
      d.categories.map(function(c){ return '<option value="' + esc(c) + '">' + esc(c) + '</option>'; }).join('');
  });
}
function staffAddCategory() {
  var name = (document.getElementById('new-cat-name').value || '').trim();
  if (!name) { showToast('⚠️ カテゴリ名を入力してください'); return; }
  apiPost('/api/staff/add-category', { category: name }).then(function(d) {
    if (d.ok) {
      showToast('✅ カテゴリ「' + name + '」を追加しました');
      document.getElementById('new-cat-name').value = '';
      loadStaffCatPane(); loadCatSelectOptions(); state.menuData = null;
    } else showToast('⚠️ ' + (d.error || '追加失敗'));
  });
}

// ---- カスタマイズ管理 ----
function loadCustomMgmt() {
  var no = parseInt(document.getElementById('custom-mgmt-no').value || '0');
  if (!no) { showToast('⚠️ メニュー番号を入力してください'); return; }
  fetch('/api/menu/' + no).then(function(r){ return r.json(); }).then(function(d) {
    if (!d.ok) { showToast('⚠️ メニューが見つかりません'); return; }
    var opts = d.customize_options || [];
    document.getElementById('custom-mgmt-name').textContent = '【' + d.item.menu_no + '】' + d.item.name;
    document.getElementById('custom-mgmt-textarea').value   = opts.join('\n');
    document.getElementById('custom-mgmt-area').style.display = '';
    // サーバー側の個別設定も取得
    fetch('/api/staff/customize/' + no).then(function(r){ return r.json(); }).then(function(r2) {
      if (r2.ok && r2.options.length > 0)
        document.getElementById('custom-mgmt-textarea').value = r2.options.join('\n');
    });
  });
}
function saveCustomMgmt() {
  var no   = parseInt(document.getElementById('custom-mgmt-no').value || '0');
  var text = document.getElementById('custom-mgmt-textarea').value;
  var opts = text.split('\n').map(function(s){ return s.trim(); }).filter(Boolean);
  apiPost('/api/staff/customize/' + no, { options: opts }).then(function(d) {
    if (d.ok) showToast('✅ カスタマイズ候補を保存しました（' + d.options.length + '件）');
    else showToast('⚠️ ' + (d.error || '保存失敗'));
  });
}

// ---- 店内状態管理 ----
function selectCongestion(level) {
  state.staffCongestion = level;
  ['low','mid','high'].forEach(function(l) {
    var btn = document.getElementById('st-btn-' + l);
    if (btn) btn.className = 'st-sel-btn' + (l === level ? ' st-sel-' + l : '');
  });
}
function changeKitchenWait(d) {
  state.staffKitchenWait = Math.max(1, (state.staffKitchenWait || 10) + d);
  document.getElementById('st-wait-mgmt').textContent = state.staffKitchenWait;
}
function saveStoreStatus() {
  var note = (document.getElementById('st-note-input').value || '').trim();
  apiPost('/api/staff/store-status', {
    congestion: state.staffCongestion,
    kitchen_wait: state.staffKitchenWait,
    note: note,
  }).then(function(d) {
    if (d.ok) {
      showToast('✅ 店内状態を更新しました');
      renderStoreStatus(d);
    } else showToast('⚠️ ' + (d.error || '更新失敗'));
  });
}

// ==========================================
// Reset
// ==========================================
function resetAndGoTop() {
  if (!confirm('会計を完了し、注文データをリセットしますか？')) return;
  apiPost('/api/session/reset', {}).then(function() {
    state.personCount = 1; state.tableNumber = null;
    state.numInput = ''; state.orderQty = 1; state.foundItem = null; state.foundItemOpts = [];
    state.menuData = null; state.inlineCat = null;
    state.toNumInput = ''; state.toOrderQty = 1; state.toFoundItem = null; state.toFoundItemOpts = []; state.toInlineCat = null;
    document.getElementById('hdr-table').textContent  = 'テーブル: -';
    document.getElementById('hdr-person').textContent = '人数: - ✎';
    var tblEl = document.getElementById('table-number');
    if (tblEl) tblEl.value = '';
    var personEl = document.getElementById('person-count');
    if (personEl) personEl.textContent = '1';
    updateBadge([]);
    var payIdle = document.getElementById('pay-idle'), payDone = document.getElementById('pay-done');
    if (payIdle) payIdle.classList.remove('hidden');
    if (payDone) payDone.classList.add('hidden');
    document.getElementById('num-value').textContent = '－';
    document.getElementById('item-found').classList.add('hidden');
    document.getElementById('item-not-found').classList.add('hidden');
    document.getElementById('add-section').classList.add('hidden');
    showScreen('screen-qr');
    showToast('✅ データをリセットしました');
  });
}
