<!DOCTYPE html>
<html lang="ja">
<head>
<meta charset="UTF-8">
<meta name="viewport" content="width=device-width, initial-scale=1.0, maximum-scale=1.0, user-scalable=no">
<title>サイゼリヤ セルフオーダー</title>
<link rel="stylesheet" href="/static/css/style.css">
</head>
<body>
<div id="app">

  <!-- ========== QR SCREEN ========== -->
  <div id="screen-qr" class="screen active">
    <div class="brand-header">
      <span class="brand-name">Saizeriya</span>
      <span class="brand-sub">セルフオーダー</span>
    </div>
    <div class="screen-body center-content">
      <div class="qr-frame">
        <div class="qr-corner tl"></div><div class="qr-corner tr"></div>
        <div class="qr-corner bl"></div><div class="qr-corner br"></div>
        <div class="qr-icon">📷</div>
        <div class="qr-line"></div>
      </div>
      <h2 class="qr-title">テーブルの<br>QRコードを読み取ってください</h2>
      <p class="qr-sub">または下のボタンで進んでください</p>
      <button class="btn btn-primary large" onclick="showScreen('screen-table')">テーブル番号を入力する</button>
    </div>
  </div>

  <!-- ========== TABLE INPUT SCREEN ========== -->
  <div id="screen-table" class="screen">
    <div class="screen-header">
      <button class="btn-back" onclick="showScreen('screen-qr')">◀ 戻る</button>
      <h1>テーブル情報入力</h1>
    </div>
    <div class="screen-body">
      <div class="form-group">
        <label class="form-label">🪑 テーブル番号</label>
        <div class="input-row">
          <input type="number" id="table-number" class="form-input" placeholder="例: 5" min="1" max="99">
          <span class="input-unit">番</span>
        </div>
      </div>
      <div class="form-group">
        <label class="form-label">👥 人数</label>
        <div class="counter-row">
          <button class="counter-btn" onclick="changePersonCount(-1)">－</button>
          <span id="person-count" class="counter-value">1</span>
          <span class="counter-unit">名</span>
          <button class="counter-btn" onclick="changePersonCount(1)">＋</button>
        </div>
      </div>
      <button class="btn btn-primary large mt-32" onclick="submitTable()">注文を始める →</button>
    </div>
  </div>

  <!-- ========== ORDER SCREEN ========== -->
  <div id="screen-order" class="screen has-tabbar">
    <div class="screen-header">
      <div class="header-chips">
        <span id="hdr-table" class="chip">テーブル: -</span>
        <span id="hdr-person" class="chip chip-clickable" onclick="openPersonModal()">人数: -  ✎</span>
      </div>
      <div style="display:flex;align-items:center;justify-content:space-between;">
        <h1>注文</h1>
        <button id="staff-logo-btn" onclick="onLogoClick()" style="background:var(--red);border:none;border-radius:8px;padding:6px 12px;cursor:pointer;display:flex;align-items:center;gap:5px;">
          <span style="color:#fff;font-size:11px;font-weight:900;letter-spacing:1px;font-style:italic;font-family:Georgia,serif;">Saizeriya</span>
          <span style="color:gold;font-size:13px;">★</span>
        </button>
      </div>
    </div>
    <div class="screen-body">
      <div class="order-left">
        <div class="num-display-box">
          <div class="num-hint">メニュー番号を入力してください</div>
          <div class="num-display"><span id="num-value">－</span></div>
          <div id="item-found" class="item-found hidden">
            <div id="item-name" class="item-name">-</div>
            <div id="item-price" class="item-price">-</div>
          </div>
          <div id="item-not-found" class="item-not-found hidden">⚠️ 該当するメニューが見つかりません</div>
        </div>
        <div class="numpad">
          <button class="nk" onclick="numKey('1')">1</button>
          <button class="nk" onclick="numKey('2')">2</button>
          <button class="nk" onclick="numKey('3')">3</button>
          <button class="nk" onclick="numKey('4')">4</button>
          <button class="nk" onclick="numKey('5')">5</button>
          <button class="nk" onclick="numKey('6')">6</button>
          <button class="nk" onclick="numKey('7')">7</button>
          <button class="nk" onclick="numKey('8')">8</button>
          <button class="nk" onclick="numKey('9')">9</button>
          <button class="nk nk-clear" onclick="numClear()">C</button>
          <button class="nk" onclick="numKey('0')">0</button>
          <button class="nk nk-del" onclick="numDel()">⌫</button>
        </div>
        <div id="add-section" class="add-section hidden">
          <div class="qty-row">
            <span class="qty-label">数量</span>
            <button class="counter-btn sm" onclick="changeOrderQty(-1)">－</button>
            <span id="order-qty" class="counter-value sm">1</span>
            <button class="counter-btn sm" onclick="changeOrderQty(1)">＋</button>
          </div>
          <button class="btn-green" onclick="openCustomModal(false)">🛒 カートに追加</button>
        </div>
      </div>
      <div class="order-right">
        <div class="order-right-header">📋 メニュー一覧（タップで番号入力 ／ ＋ でカートに追加）</div>
        <div class="inline-cat-tabs" id="inline-cat-tabs"></div>
        <div class="inline-menu-list" id="inline-menu-list"></div>
      </div>
    </div>
    <div class="tab-bar">
      <button class="tab active" onclick="showScreen('screen-order')"><span class="ti">📝</span><span class="tl">注文</span></button>
      <button class="tab" onclick="showScreen('screen-takeout')"><span class="ti">🥡</span><span class="tl">お持ち帰り</span></button>
      <button class="tab" onclick="showScreen('screen-cart')"><span class="ti">🛒</span><span id="badge1" class="badge" style="display:none">0</span><span class="tl">カート</span></button>
      <button class="tab" onclick="showScreen('screen-history')"><span class="ti">🕐</span><span class="tl">履歴</span></button>
      <button class="tab" onclick="showScreen('screen-service')"><span class="ti">ℹ️</span><span class="tl">案内</span></button>
      <button class="tab" onclick="showScreen('screen-status')"><span class="ti">📊</span><span class="tl">店内状態</span></button>
    </div>
  </div>

  <!-- ========== TAKEOUT SCREEN ========== -->
  <div id="screen-takeout" class="screen has-tabbar">
    <div class="screen-header">
      <div class="header-chips">
        <span id="hdr-table-to" class="chip">テーブル: -</span>
        <span class="chip" style="background:#fff3e0;color:#e67e22;border-color:#e67e22;">🥡 お持ち帰り</span>
      </div>
      <h1 style="color:#e67e22;">お持ち帰り注文</h1>
    </div>
    <div class="screen-body">
      <!-- 左ペイン：テンキー（注文画面と同一構造） -->
      <div class="order-left">
        <div class="num-display-box" style="border-color:#e67e22;">
          <div class="num-hint" style="color:#e67e22;">🥡 メニュー番号を入力</div>
          <div class="num-display"><span id="to-num-value">－</span></div>
          <div id="to-item-found" class="item-found hidden">
            <div id="to-item-name" class="item-name">-</div>
            <div id="to-item-price" class="item-price">-</div>
          </div>
          <div id="to-item-not-found" class="item-not-found hidden">⚠️ 該当するメニューが見つかりません</div>
        </div>
        <div class="numpad">
          <button class="nk" onclick="toNumKey('1')">1</button>
          <button class="nk" onclick="toNumKey('2')">2</button>
          <button class="nk" onclick="toNumKey('3')">3</button>
          <button class="nk" onclick="toNumKey('4')">4</button>
          <button class="nk" onclick="toNumKey('5')">5</button>
          <button class="nk" onclick="toNumKey('6')">6</button>
          <button class="nk" onclick="toNumKey('7')">7</button>
          <button class="nk" onclick="toNumKey('8')">8</button>
          <button class="nk" onclick="toNumKey('9')">9</button>
          <button class="nk nk-clear" onclick="toNumClear()">C</button>
          <button class="nk" onclick="toNumKey('0')">0</button>
          <button class="nk nk-del" onclick="toNumDel()">⌫</button>
        </div>
        <div id="to-add-section" class="add-section hidden">
          <div class="qty-row">
            <span class="qty-label">数量</span>
            <button class="counter-btn sm" onclick="changeToQty(-1)">－</button>
            <span id="to-order-qty" class="counter-value sm">1</span>
            <button class="counter-btn sm" onclick="changeToQty(1)">＋</button>
          </div>
          <button class="btn-green" style="background:#e67e22;" onclick="openCustomModal(true)">🥡 カートに追加</button>
        </div>
      </div>
      <!-- 右ペイン：インラインメニュー（注文画面と同一構造） -->
      <div class="order-right" style="border-top:3px solid #e67e22;">
        <div class="order-right-header" style="background:#fff8f0;color:#e67e22;">🥡 お持ち帰りメニュー一覧</div>
        <div class="inline-cat-tabs" id="to-inline-cat-tabs"></div>
        <div class="inline-menu-list" id="to-inline-menu-list"></div>
      </div>
    </div>
    <div class="tab-bar">
      <button class="tab" onclick="showScreen('screen-order')"><span class="ti">📝</span><span class="tl">注文</span></button>
      <button class="tab active" onclick="showScreen('screen-takeout')"><span class="ti">🥡</span><span class="tl">お持ち帰り</span></button>
      <button class="tab" onclick="showScreen('screen-cart')"><span class="ti">🛒</span><span id="badge2" class="badge" style="display:none">0</span><span class="tl">カート</span></button>
      <button class="tab" onclick="showScreen('screen-history')"><span class="ti">🕐</span><span class="tl">履歴</span></button>
      <button class="tab" onclick="showScreen('screen-service')"><span class="ti">ℹ️</span><span class="tl">案内</span></button>
      <button class="tab" onclick="showScreen('screen-status')"><span class="ti">📊</span><span class="tl">店内状態</span></button>
    </div>
  </div>

  <!-- ========== CART SCREEN ========== -->
  <div id="screen-cart" class="screen has-tabbar">
    <div class="screen-header">
      <button class="btn-back" onclick="showScreen('screen-order')">◀ 戻る</button>
      <h1>注文かご</h1>
    </div>
    <div class="screen-body scrollable">
      <div id="cart-empty" class="empty-state">
        <div class="empty-icon">🛒</div>
        <p>カートは空です</p>
        <button class="btn btn-outline" onclick="showScreen('screen-order')">メニューを選ぶ</button>
      </div>
      <div id="cart-list"></div>
    </div>
    <div id="cart-footer" class="screen-footer hidden">
      <div class="total-row">
        <span class="total-label">合計（税込）</span>
        <span id="cart-total" class="total-value">¥0</span>
      </div>
      <div style="display:flex;gap:10px;margin-top:10px;">
        <button class="btn btn-primary large" style="flex:1;" onclick="confirmOrder('dine_in')">✅ 店内で注文する</button>
        <button class="btn large" style="flex:1;background:#e67e22;color:#fff;border-radius:12px;font-size:15px;font-weight:800;border:none;cursor:pointer;" onclick="confirmOrder('takeout')">🥡 お持ち帰りで注文</button>
      </div>
    </div>
    <div class="tab-bar">
      <button class="tab" onclick="showScreen('screen-order')"><span class="ti">📝</span><span class="tl">注文</span></button>
      <button class="tab" onclick="showScreen('screen-takeout')"><span class="ti">🥡</span><span class="tl">お持ち帰り</span></button>
      <button class="tab active" onclick="showScreen('screen-cart')"><span class="ti">🛒</span><span id="badge3" class="badge" style="display:none">0</span><span class="tl">カート</span></button>
      <button class="tab" onclick="showScreen('screen-history')"><span class="ti">🕐</span><span class="tl">履歴</span></button>
      <button class="tab" onclick="showScreen('screen-service')"><span class="ti">ℹ️</span><span class="tl">案内</span></button>
      <button class="tab" onclick="showScreen('screen-status')"><span class="ti">📊</span><span class="tl">店内状態</span></button>
    </div>
  </div>

  <!-- ========== CONFIRMED SCREEN ========== -->
  <div id="screen-confirmed" class="screen">
    <div class="screen-body center-content scrollable">
      <div id="confirmed-icon" class="big-check">✅</div>
      <h2 id="confirmed-title" class="confirmed-title">ご注文を承りました！</h2>
      <p class="confirmed-sub">しばらくお待ちください</p>
      <div id="confirmed-detail" class="confirmed-detail"></div>
      <button class="btn btn-primary large mt-32" onclick="showScreen('screen-order')">続けて注文する</button>
      <button class="btn btn-outline large mt-16" onclick="showScreen('screen-history')">注文履歴を見る</button>
    </div>
  </div>

  <!-- ========== HISTORY SCREEN ========== -->
  <div id="screen-history" class="screen has-tabbar">
    <div class="screen-header">
      <button class="btn-back" onclick="showScreen('screen-order')">◀ 戻る</button>
      <h1>注文履歴</h1>
    </div>
    <div class="screen-body scrollable">
      <div id="history-empty" class="empty-state">
        <div class="empty-icon">🕐</div>
        <p>まだ注文がありません</p>
      </div>
      <div id="history-list"></div>
    </div>
    <div class="tab-bar">
      <button class="tab" onclick="showScreen('screen-order')"><span class="ti">📝</span><span class="tl">注文</span></button>
      <button class="tab" onclick="showScreen('screen-takeout')"><span class="ti">🥡</span><span class="tl">お持ち帰り</span></button>
      <button class="tab" onclick="showScreen('screen-cart')"><span class="ti">🛒</span><span id="badge4" class="badge" style="display:none">0</span><span class="tl">カート</span></button>
      <button class="tab active" onclick="showScreen('screen-history')"><span class="ti">🕐</span><span class="tl">履歴</span></button>
      <button class="tab" onclick="showScreen('screen-service')"><span class="ti">ℹ️</span><span class="tl">案内</span></button>
      <button class="tab" onclick="showScreen('screen-status')"><span class="ti">📊</span><span class="tl">店内状態</span></button>
    </div>
  </div>

  <!-- ========== SERVICE SCREEN ========== -->
  <div id="screen-service" class="screen has-tabbar">
    <div class="screen-header">
      <button class="btn-back" onclick="showScreen('screen-order')">◀ 戻る</button>
      <h1>サービス・案内</h1>
    </div>
    <div class="screen-body scrollable">
      <div class="service-grid">
        <button class="svc-card" onclick="svcTap('call'); showScreen('screen-call')">
          <span class="svc-icon">🔔</span><span class="svc-label">店員を呼ぶ</span>
        </button>
        <button class="svc-card" onclick="svcTap('payment'); showPayment()">
          <span class="svc-icon">💳</span><span class="svc-label">お会計</span>
        </button>
        <button class="svc-card" onclick="svcTap('water'); showScreen('screen-water')">
          <span class="svc-icon">💧</span><span class="svc-label">お水・<br>セルフ案内</span>
        </button>
        <button class="svc-card" onclick="svcTap('drink'); showScreen('screen-drinkbar')">
          <span class="svc-icon">🥤</span><span class="svc-label">ドリンクバー<br>案内</span>
        </button>
      </div>
    </div>
    <div class="tab-bar">
      <button class="tab" onclick="showScreen('screen-order')"><span class="ti">📝</span><span class="tl">注文</span></button>
      <button class="tab" onclick="showScreen('screen-takeout')"><span class="ti">🥡</span><span class="tl">お持ち帰り</span></button>
      <button class="tab" onclick="showScreen('screen-cart')"><span class="ti">🛒</span><span id="badge5" class="badge" style="display:none">0</span><span class="tl">カート</span></button>
      <button class="tab" onclick="showScreen('screen-history')"><span class="ti">🕐</span><span class="tl">履歴</span></button>
      <button class="tab active" onclick="showScreen('screen-service')"><span class="ti">ℹ️</span><span class="tl">案内</span></button>
      <button class="tab" onclick="showScreen('screen-status')"><span class="ti">📊</span><span class="tl">店内状態</span></button>
    </div>
  </div>

  <!-- ========== STORE STATUS SCREEN ========== -->
  <div id="screen-status" class="screen has-tabbar">
    <div class="screen-header">
      <button class="btn-back" onclick="showScreen('screen-order')">◀ 戻る</button>
      <h1>📊 店内状態</h1>
    </div>
    <div class="screen-body scrollable" style="padding:16px 20px;display:flex;flex-direction:column;gap:14px;">

      <!-- 混雑バナー -->
      <div id="st-congestion-card" class="st-banner st-low">
        <div id="st-congestion-icon" class="st-banner-icon">🟢</div>
        <div>
          <div class="st-banner-label">現在の混雑状況</div>
          <div id="st-congestion-text" class="st-banner-val">空いています</div>
        </div>
      </div>

      <!-- 調理時間バー -->
      <div class="st-card">
        <div class="st-card-title">🍳 キッチン調理目安</div>
        <div style="display:flex;align-items:baseline;gap:6px;margin:8px 0 10px;">
          <span id="st-wait-num" style="font-size:38px;font-weight:900;line-height:1;">10</span>
          <span style="font-size:16px;color:#999;font-weight:700;">分</span>
        </div>
        <div class="st-bar-track"><div id="st-wait-bar" class="st-bar-fill st-bar-low" style="width:33%"></div></div>
        <div style="display:flex;justify-content:space-between;margin-top:4px;">
          <span style="font-size:10px;color:#aaa;">0分</span>
          <span style="font-size:10px;color:#aaa;">15分</span>
          <span style="font-size:10px;color:#aaa;">30分+</span>
        </div>
      </div>

      <!-- 2列グリッド -->
      <div style="display:grid;grid-template-columns:1fr 1fr;gap:12px;">
        <div class="st-card" style="text-align:center;">
          <div style="font-size:28px;margin-bottom:4px;">🪑</div>
          <div style="font-size:12px;color:#999;font-weight:700;">席の空き</div>
          <div id="st-seats" style="font-size:20px;font-weight:900;margin-top:2px;">あり</div>
        </div>
        <div class="st-card" style="text-align:center;">
          <div style="font-size:28px;margin-bottom:4px;">⏱️</div>
          <div style="font-size:12px;color:#999;font-weight:700;">お持ち帰り待ち</div>
          <div id="st-takeout-wait" style="font-size:20px;font-weight:900;margin-top:2px;">短め</div>
        </div>
      </div>

      <!-- スタッフノート -->
      <div class="st-card" id="st-note-card" style="display:none;">
        <div class="st-card-title">📢 スタッフからのお知らせ</div>
        <div id="st-note-text" style="font-size:14px;color:#444;margin-top:8px;line-height:1.6;"></div>
      </div>

      <!-- 案内メッセージ -->
      <div class="st-card">
        <div class="st-card-title">ℹ️ ご案内</div>
        <div class="st-info-row"><span class="st-info-icon">💧</span><div><div style="font-size:14px;font-weight:700;">お水はセルフサービスです</div><div style="font-size:12px;color:#aaa;">レジ横ウォーターサーバーをご利用ください</div></div></div>
        <div class="st-info-row"><span class="st-info-icon">🔔</span><div><div style="font-size:14px;font-weight:700;">ご不明な点は「案内」タブからどうぞ</div><div style="font-size:12px;color:#aaa;">店員呼び出しもご利用いただけます</div></div></div>
      </div>
      <div style="font-size:11px;color:#bbb;text-align:right;" id="st-updated">更新: 起動時</div>
    </div>
    <div class="tab-bar">
      <button class="tab" onclick="showScreen('screen-order')"><span class="ti">📝</span><span class="tl">注文</span></button>
      <button class="tab" onclick="showScreen('screen-takeout')"><span class="ti">🥡</span><span class="tl">お持ち帰り</span></button>
      <button class="tab" onclick="showScreen('screen-cart')"><span class="ti">🛒</span><span id="badge6" class="badge" style="display:none">0</span><span class="tl">カート</span></button>
      <button class="tab" onclick="showScreen('screen-history')"><span class="ti">🕐</span><span class="tl">履歴</span></button>
      <button class="tab" onclick="showScreen('screen-service')"><span class="ti">ℹ️</span><span class="tl">案内</span></button>
      <button class="tab active" onclick="showScreen('screen-status')"><span class="ti">📊</span><span class="tl">店内状態</span></button>
    </div>
  </div>

  <!-- ========== CALL STAFF SCREEN ========== -->
  <div id="screen-call" class="screen">
    <div class="screen-header">
      <button class="btn-back" onclick="showScreen('screen-service')">◀ 戻る</button>
      <h1>店員呼び出し</h1>
    </div>
    <div class="screen-body center-content">
      <div id="call-idle">
        <div class="big-icon">🔔</div>
        <h2>店員をお呼びしますか？</h2>
        <button class="btn btn-primary large mt-32" onclick="doCallStaff()">店員を呼ぶ</button>
      </div>
      <div id="call-active" class="hidden">
        <div class="big-icon bell-anim">🔔</div>
        <h2 class="pulse-text">店員を呼び出し中...</h2>
        <p>しばらくお待ちください</p>
        <button class="btn btn-outline large mt-32" onclick="cancelCall()">キャンセル</button>
      </div>
    </div>
  </div>

  <!-- ========== PAYMENT SCREEN ========== -->
  <div id="screen-payment" class="screen">
    <div class="screen-header">
      <button class="btn-back" onclick="showScreen('screen-service')">◀ 戻る</button>
      <h1>お会計</h1>
    </div>
    <div class="screen-body center-content scrollable">
      <div id="pay-idle">
        <div class="big-icon">💳</div>
        <div class="pay-total-box">
          <div class="pay-total-label">ご注文合計（税込）</div>
          <div id="pay-total" class="pay-total-amount">¥0</div>
        </div>
        <p class="pay-note">お会計をご希望の場合は<br>下のボタンを押してください</p>
        <button class="btn btn-primary large mt-24" onclick="doRequestPayment()">会計を依頼する</button>
      </div>
      <div id="pay-done" class="pay-done-wrap hidden">
        <div style="text-align:center;margin-bottom:16px;">
          <span style="font-size:56px;display:inline-block;">✅</span>
          <h2 style="font-size:22px;font-weight:900;margin-top:8px;">会計依頼を受け付けました</h2>
          <p style="color:var(--text-3);margin-top:4px;font-size:14px;">スタッフがお伺いします</p>
        </div>
        <div class="pay-done-card">
          <h3>📋 ご注文情報</h3>
          <div class="pay-info-row"><span class="pay-info-icon">🪑</span><div><div class="pay-info-label">テーブル番号</div><div class="pay-info-value" id="pay-done-table">－</div></div></div>
          <div class="pay-info-row"><span class="pay-info-icon">👥</span><div><div class="pay-info-label">人数</div><div class="pay-info-value" id="pay-done-person">－</div></div></div>
          <div class="pay-info-row"><span class="pay-info-icon">💴</span><div><div class="pay-info-label">お支払い合計（税込）</div><div class="pay-info-value red" id="pay-done-total">¥0</div></div></div>
        </div>
        <button class="btn btn-outline large mt-16" onclick="resetAndGoTop()">✅ 会計完了・次のお客様へ</button>
      </div>
    </div>
  </div>

  <!-- ========== WATER / DRINKBAR SCREENS ========== -->
  <div id="screen-water" class="screen">
    <div class="screen-header"><button class="btn-back" onclick="showScreen('screen-service')">◀ 戻る</button><h1>お水・セルフ案内</h1></div>
    <div class="screen-body scrollable">
      <div class="info-card"><span class="info-card-icon">💧</span><h3>お水はセルフサービスです</h3><p>お水は店内のウォーターサーバーをご自由にご利用ください。</p><ul class="ilist"><li>ウォーターサーバーはレジ付近にございます</li><li>コップはテーブル上段にご用意しています</li><li>おかわりは何度でも無料です</li></ul></div>
    </div>
  </div>
  <div id="screen-drinkbar" class="screen">
    <div class="screen-header"><button class="btn-back" onclick="showScreen('screen-service')">◀ 戻る</button><h1>ドリンクバー案内</h1></div>
    <div class="screen-body scrollable">
      <div class="info-card"><span class="info-card-icon">🥤</span><h3>ドリンクバーのご利用方法</h3><ol class="ilist numbered"><li>ドリンクバーをご注文ください（メニュー番号: <strong>601</strong>）</li><li>ドリンクバーコーナーへお進みください</li><li>お好きなグラスをお取りください</li><li>マシンのボタンを押してお飲み物を注いでください</li><li>おかわりは何度でも無料です</li></ol></div>
    </div>
  </div>

</div><!-- #app -->

<!-- ========== カスタマイズモーダル ========== -->
<div id="modal-custom" class="modal-overlay hidden" onclick="closeCustomModal(event)">
  <div class="custom-sheet" onclick="event.stopPropagation()">
    <div class="custom-sheet-hdr">
      <div>
        <div class="custom-sheet-name" id="custom-item-name">商品名</div>
        <div style="font-size:12px;color:#999;margin-top:2px;">カスタマイズを選んでカートに追加</div>
      </div>
      <button onclick="closeCustomModal(null)" style="background:none;border:none;font-size:22px;cursor:pointer;color:#aaa;padding:4px 8px;">✕</button>
    </div>
    <div class="custom-sheet-body">
      <div class="custom-section-lbl">数量</div>
      <div class="counter-row" style="gap:16px;margin-bottom:4px;">
        <button class="counter-btn" onclick="changeCustomQty(-1)">－</button>
        <span id="custom-qty" class="counter-value">1</span>
        <button class="counter-btn" onclick="changeCustomQty(1)">＋</button>
      </div>
      <div id="custom-chips-section">
        <div class="custom-section-lbl">カスタマイズ（複数選択可）</div>
        <div class="custom-chips" id="custom-chips"></div>
      </div>
      <div class="custom-section-lbl">自由入力メモ（任意）</div>
      <textarea id="custom-free" class="custom-free-input" rows="2" placeholder="例: アレルギー対応など"></textarea>
    </div>
    <div class="custom-sheet-footer">
      <button class="btn btn-outline" style="flex:1;" onclick="closeCustomModal(null)">キャンセル</button>
      <button id="custom-add-btn" class="btn btn-primary" style="flex:2;" onclick="addToCartWithCustom()">🛒 カートに追加</button>
    </div>
  </div>
</div>

<!-- ========== PERSON COUNT MODAL ========== -->
<div id="modal-person" class="modal-overlay hidden" onclick="closePersonModal(event)">
  <div class="modal-box">
    <div class="modal-title">👥 人数を変更</div>
    <div class="counter-row" style="justify-content:center;margin:24px 0;">
      <button class="counter-btn" onclick="changePersonInModal(-1)">－</button>
      <span id="modal-person-count" class="counter-value">1</span>
      <span class="counter-unit">名</span>
      <button class="counter-btn" onclick="changePersonInModal(1)">＋</button>
    </div>
    <div class="modal-btns">
      <button class="btn btn-outline" onclick="closePersonModal(null)">キャンセル</button>
      <button class="btn btn-primary" onclick="savePersonCount()">変更する</button>
    </div>
  </div>
</div>

<div id="toast" class="toast hidden"></div>

<!-- ===== スタッフ管理パネル ===== -->
<div id="staff-overlay" onclick="staffOverlayBg(event)" style="display:none;position:fixed;inset:0;background:rgba(0,0,0,.65);z-index:900;align-items:flex-start;justify-content:center;padding:16px;overflow-y:auto;">
  <div style="background:#fff;border-radius:16px;width:100%;max-width:600px;box-shadow:0 16px 56px rgba(0,0,0,.35);overflow:hidden;margin:auto;animation:slideUp .22s ease;">
    <div style="background:linear-gradient(135deg,#1a1a1a,#3a3a3a);color:#fff;padding:16px 20px;display:flex;align-items:center;justify-content:space-between;">
      <div style="display:flex;align-items:center;gap:10px;">
        <span style="background:#c9932a;color:#1a1a1a;font-size:10px;font-weight:900;padding:3px 10px;border-radius:20px;">STAFF ONLY</span>
        <span style="font-size:17px;font-weight:800;">スタッフ管理画面</span>
      </div>
      <button onclick="closeStaffPanel()" style="background:rgba(255,255,255,.2);border:none;color:#fff;width:32px;height:32px;border-radius:50%;cursor:pointer;font-size:18px;">✕</button>
    </div>
    <!-- スタッフタブ -->
    <div style="display:flex;border-bottom:2px solid #e0e0e0;background:#fff;overflow-x:auto;">
      <button id="stab-price"   onclick="switchStaffTab('price')"   class="stab active-stab">💴 価格</button>
      <button id="stab-add"     onclick="switchStaffTab('add')"     class="stab">➕ 追加</button>
      <button id="stab-cat"     onclick="switchStaffTab('cat')"     class="stab">📂 カテゴリ</button>
      <button id="stab-custom"  onclick="switchStaffTab('custom')"  class="stab">✏️ カスタマイズ</button>
      <button id="stab-status"  onclick="switchStaffTab('status')"  class="stab">📊 店内状態</button>
    </div>

    <!-- 価格変更 -->
    <div id="staff-pane-price" class="staff-pane">
      <p style="font-size:12px;color:#999;margin-bottom:12px;">変更したい商品の価格を入力して「保存」を押してください。</p>
      <div id="staff-price-list"><p style="color:#999;text-align:center;padding:20px;">読み込み中…</p></div>
    </div>

    <!-- メニュー追加 -->
    <div id="staff-pane-add" class="staff-pane" style="display:none;">
      <p style="font-size:12px;color:#999;margin-bottom:16px;">新しいメニューを追加してください。</p>
      <div style="display:flex;flex-direction:column;gap:14px;">
        <div><label class="stf-label">商品名 <span style="color:var(--red);">*</span></label><input id="new-item-name" type="text" placeholder="例: 新作マルゲリータ" class="stf-input"></div>
        <div><label class="stf-label">カテゴリ <span style="color:var(--red);">*</span></label><select id="new-item-cat" class="stf-input stf-select"><option value="">選択してください</option></select></div>
        <div><label class="stf-label">価格（税込・円） <span style="color:var(--red);">*</span></label><input id="new-item-price" type="number" min="1" placeholder="例: 500" class="stf-input"></div>
        <button onclick="staffAddItem()" class="stf-submit">✅ メニューに追加する</button>
      </div>
    </div>

    <!-- カテゴリ追加 -->
    <div id="staff-pane-cat" class="staff-pane" style="display:none;">
      <p style="font-size:12px;color:#999;margin-bottom:16px;">新しいカテゴリを追加すると、メニュー一覧のタブとして表示されます。</p>
      <div style="margin-bottom:20px;">
        <div class="stf-label" style="margin-bottom:8px;">📋 現在のカテゴリ</div>
        <div id="staff-cat-list" style="display:flex;flex-wrap:wrap;gap:8px;min-height:32px;"><span style="color:#aaa;font-size:13px;">読み込み中…</span></div>
      </div>
      <div style="border-top:2px solid #f0f0f0;padding-top:16px;">
        <div class="stf-label" style="margin-bottom:8px;">➕ 新しいカテゴリ</div>
        <div style="display:flex;gap:10px;">
          <input id="new-cat-name" type="text" placeholder="例: 季節限定メニュー" class="stf-input" style="flex:1;">
          <button onclick="staffAddCategory()" class="stf-submit" style="white-space:nowrap;padding:11px 20px;">追加する</button>
        </div>
      </div>
    </div>

    <!-- カスタマイズ管理 -->
    <div id="staff-pane-custom" class="staff-pane" style="display:none;">
      <p style="font-size:12px;color:#999;margin-bottom:12px;">メニュー番号を入力してカスタマイズ候補を編集できます。</p>
      <div style="display:flex;gap:10px;margin-bottom:14px;">
        <input id="custom-mgmt-no" type="number" placeholder="メニュー番号" class="stf-input" style="flex:1;">
        <button onclick="loadCustomMgmt()" class="stf-submit" style="white-space:nowrap;padding:11px 20px;">読み込む</button>
      </div>
      <div id="custom-mgmt-area" style="display:none;">
        <div class="stf-label" style="margin-bottom:6px;" id="custom-mgmt-name">-</div>
        <div class="stf-label" style="margin-bottom:8px;font-weight:700;">候補一覧（1行1オプション）</div>
        <textarea id="custom-mgmt-textarea" rows="6" class="stf-input" style="font-size:14px;line-height:1.8;resize:vertical;" placeholder="麺硬め&#10;パルメザンチーズ多め&#10;辛さ控えめ"></textarea>
        <button onclick="saveCustomMgmt()" class="stf-submit" style="margin-top:10px;">💾 保存する</button>
      </div>
    </div>

    <!-- 店内状態変更 -->
    <div id="staff-pane-status" class="staff-pane" style="display:none;">
      <p style="font-size:12px;color:#999;margin-bottom:16px;">店内の混雑状況・調理時間を設定してください。</p>
      <div class="stf-label" style="margin-bottom:10px;">混雑状況</div>
      <div style="display:flex;gap:10px;margin-bottom:18px;">
        <button id="st-btn-low"  onclick="selectCongestion('low')"  class="st-sel-btn st-sel-low">🟢 空いている</button>
        <button id="st-btn-mid"  onclick="selectCongestion('mid')"  class="st-sel-btn">🟡 やや混雑</button>
        <button id="st-btn-high" onclick="selectCongestion('high')" class="st-sel-btn">🔴 混雑中</button>
      </div>
      <div class="stf-label" style="margin-bottom:8px;">キッチン調理目安（分）</div>
      <div style="display:flex;align-items:center;gap:14px;margin-bottom:18px;">
        <button class="counter-btn" onclick="changeKitchenWait(-5)">－</button>
        <span id="st-wait-mgmt" style="font-size:26px;font-weight:900;min-width:50px;text-align:center;">10</span>
        <span style="color:#999;font-weight:700;">分</span>
        <button class="counter-btn" onclick="changeKitchenWait(5)">＋</button>
      </div>
      <div class="stf-label" style="margin-bottom:8px;">お客様へのお知らせ（任意）</div>
      <textarea id="st-note-input" rows="3" class="stf-input" style="font-size:14px;resize:vertical;" placeholder="例: 本日はお席の用意に少々お時間をいただいております"></textarea>
      <button onclick="saveStoreStatus()" class="stf-submit" style="margin-top:12px;">📊 状態を更新する</button>
    </div>

  </div>
</div>

<script src="/static/js/app.js"></script>
</body>
</html>
