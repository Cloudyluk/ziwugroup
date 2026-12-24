
(function () {
  var links = document.getElementById('navLinks');
  var burger = document.getElementById('burger');
  if (burger && links) {
    burger.addEventListener('click', function () {
      links.classList.toggle('open');
      var en = document.documentElement.lang === 'en';
      burger.textContent = links.classList.contains('open') ? (en ? 'Close' : '关闭') : (en ? 'Menu' : '菜单');
    });
  }
  // 移动端：先展开「服务」子菜单再进页面
  var narrow = window.matchMedia('(max-width:960px)');
  document.querySelectorAll('.navlinks .drop > a').forEach(function (a) {
    a.addEventListener('click', function (e) {
      var drop = a.parentElement;
      if (narrow.matches && !drop.classList.contains('open')) {
        e.preventDefault();
        drop.classList.add('open');
      }
    });
  });
  document.querySelectorAll('#navLinks a').forEach(function (a) {
    a.addEventListener('click', function () {
      if (links && !narrow.matches) links.classList.remove('open');
    });
  });
  // FAQ 手风琴
  document.addEventListener('click', function (e) {
    var q = e.target.closest && e.target.closest('.faq-q');
    if (!q) return;
    var item = q.parentElement, wasOpen = item.classList.contains('open');
    document.querySelectorAll('.faq-item').forEach(function (i) { i.classList.remove('open'); });
    if (!wasOpen) item.classList.add('open');
  });
  // 服务页左侧阶段导航跟随
  var idx = document.getElementById('svIndex');
  if (idx) {
    var stages = [].slice.call(document.querySelectorAll('#svList .stage'));
    var marks = [].slice.call(idx.querySelectorAll('a'));
    var tick = function () {
      var cur = stages.length ? stages[0].id : '';
      stages.forEach(function (st) { if (st.getBoundingClientRect().top <= 160) cur = st.id; });
      marks.forEach(function (a) { a.classList.toggle('on', a.getAttribute('href') === '#' + cur); });
    };
    window.addEventListener('scroll', tick, { passive: true });
    tick();
  }
})();

// pilot mega menu tabs
document.querySelectorAll('.mega-panel').forEach(function(panel){
  var tabs=panel.querySelectorAll('.mega-tab'), panes=panel.querySelectorAll('.mega-pane');
  tabs.forEach(function(tab){
    var act=function(){
      tabs.forEach(function(t){t.classList.toggle('on',t===tab)});
      panes.forEach(function(p){p.classList.toggle('on',p.dataset.pane===tab.dataset.mega)});
    };
    tab.addEventListener('mouseenter',act);
    tab.addEventListener('click',act);
    tab.addEventListener('focus',act);
  });
});

// pilot pricing tabs
document.querySelectorAll('.price-tabs').forEach(function(bar){
  var tabs=bar.querySelectorAll('.price-tab');
  tabs.forEach(function(tab){
    tab.addEventListener('click',function(){
      tabs.forEach(function(t){t.classList.toggle('on',t===tab)});
      document.querySelectorAll('.price-pane').forEach(function(p){
        p.classList.toggle('on',p.dataset.ppane===tab.dataset.ptab)});
    });
  });
});

/* pr2 pricing toggle + slider */
document.querySelectorAll('.pr2-switch').forEach(function(sw){
  sw.addEventListener('click',function(){
    var year=sw.classList.toggle('year');
    var box=sw.closest('.pr2-toggle');
    box.querySelectorAll('[data-cycle]').forEach(function(s){
      s.classList.toggle('on',(s.dataset.cycle==='y')===year)});
    var note=document.querySelector('.pr2-cycle-note');
    if(note){var en=document.documentElement.lang.indexOf('en')===0;
      note.textContent=year?(en?'Yearly engagement, monthly brief, annual reconciliation included.':'按年签约，按月交付简报，含汇算清缴。')
        :(en?'Monthly engagement, monthly brief.':'按月签约，按月交付简报。');}
  });
});
document.querySelectorAll('.pr2-range').forEach(function(r){
  r.addEventListener('input',function(){
    var out=r.closest('.pr2-slider').querySelector('.pr2-slider-out');
    if(out)out.textContent=r.value+' '+r.dataset.unit;
  });
});
