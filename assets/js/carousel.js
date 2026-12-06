/* Progressive: without it the carousels keep their still layout, a before and after stays split in half and the trailer stays a link. */
(function () {
  var mq = null;
  var paused = false;
  try {
    mq = window.matchMedia('(prefers-reduced-motion: reduce)');
    paused = !!mq.matches;
    if (mq.addEventListener) {
      mq.addEventListener('change', function (e) { paused = !!e.matches; });
    }
  } catch (e) {}

  function mod(a, b) {
    return ((a % b) + b) % b;
  }

  function mount(root) {
    var ms = Number(root.getAttribute('data-car')) || 3800;
    var items = Array.prototype.slice.call(root.querySelectorAll('[data-ci]')).sort(function (a, b) {
      return Number(a.getAttribute('data-ci')) - Number(b.getAttribute('data-ci'));
    });
    var dots = Array.prototype.slice.call(root.querySelectorAll('[data-dot]')).sort(function (a, b) {
      return Number(a.getAttribute('data-dot')) - Number(b.getAttribute('data-dot'));
    });
    var N = items.length;
    if (!N) return;

    var i = 0;
    var hold = false;
    var until = 0;
    var tx = null;

    function paint() {
      for (var k = 0; k < N; k++) {
        for (var p = 0; p < N; p++) items[k].classList.remove('p' + p);
        items[k].classList.add('p' + mod(k - i, N));
      }
      for (var d = 0; d < dots.length; d++) {
        dots[d].classList.toggle('on', d === i);
        dots[d].classList.toggle('off', d !== i);
      }
    }

    function go(k) {
      until = Date.now() + 9000;
      i = mod(k, N);
      paint();
    }

    root.addEventListener('click', function (e) {
      var btn = e.target.closest ? e.target.closest('[data-go],[data-step]') : null;
      if (!btn || !root.contains(btn)) return;
      if (btn.hasAttribute('data-go')) {
        go(Number(btn.getAttribute('data-go')));
      } else if (btn.hasAttribute('data-step')) {
        go(i + Number(btn.getAttribute('data-step')));
      }
    });
    root.addEventListener('carhold', function () { until = Date.now() + 9000; });
    root.addEventListener('mouseenter', function () { hold = true; });
    root.addEventListener('mouseleave', function () { hold = false; });
    root.addEventListener('touchstart', function (e) {
      tx = e.touches && e.touches[0] ? e.touches[0].clientX : null;
    }, { passive: true });
    root.addEventListener('touchend', function (e) {
      if (tx == null) return;
      var x = e.changedTouches && e.changedTouches[0] ? e.changedTouches[0].clientX : tx;
      var d = x - tx;
      tx = null;
      if (d < -40) go(i + 1);
      else if (d > 40) go(i - 1 + N);
    });

    root.classList.add('live');
    paint();

    setInterval(function () {
      if (hold || paused || (until && Date.now() < until)) return;
      i = mod(i + 1, N);
      paint();
    }, ms);
  }

  // Before and after: pointer drag or the range input moves --x. Its touches stay out of the carousel swipe.
  function compare(box) {
    var input = box.querySelector('input[type="range"]');
    var screen = box.querySelector('.bascr');
    if (!screen) return;
    var down = false;
    var moved = false;
    var sx = 0;

    function set(v) {
      if (!isFinite(v)) return;
      v = Math.max(0, Math.min(100, v));
      box.style.setProperty('--x', v + '%');
      if (input) input.value = String(Math.round(v));
    }
    function at(e) {
      var r = screen.getBoundingClientRect();
      return r.width ? (e.clientX - r.left) / r.width * 100 : NaN;
    }
    function hold() {
      var ev;
      try { ev = new CustomEvent('carhold', { bubbles: true }); } catch (err) { return; }
      box.dispatchEvent(ev);
    }
    function centred() {
      var item = box.closest ? box.closest('[data-ci]') : null;
      return !item || item.classList.contains('p0') || !item.closest('.live');
    }

    box.addEventListener('pointerdown', function (e) {
      if (e.button > 0 || !centred()) return;
      down = true;
      moved = false;
      sx = e.clientX;
      try { box.setPointerCapture(e.pointerId); } catch (err) {}
      if (e.pointerType === 'mouse') {
        set(at(e));
        hold();
      }
    });
    box.addEventListener('pointermove', function (e) {
      if (!down) return;
      if (!moved && Math.abs(e.clientX - sx) < 4) return;
      moved = true;
      set(at(e));
      hold();
    });
    box.addEventListener('pointerup', function (e) {
      if (down && !moved && e.pointerType !== 'mouse') {
        set(at(e));
        hold();
      }
      down = false;
    });
    box.addEventListener('pointercancel', function () { down = false; });
    box.addEventListener('touchstart', function (e) { e.stopPropagation(); }, { passive: true });
    box.addEventListener('touchend', function (e) { e.stopPropagation(); });
    if (input) {
      input.addEventListener('input', function () {
        set(Number(input.value));
        hold();
      });
    }
    box.classList.add('live');
    set(50);
  }

  var bas = document.querySelectorAll('[data-ba]');
  for (var b = 0; b < bas.length; b++) compare(bas[b]);

  var nodes = document.querySelectorAll('[data-car]');
  for (var k = 0; k < nodes.length; k++) mount(nodes[k]);

  var yts = document.querySelectorAll('[data-yt]');
  for (var y = 0; y < yts.length; y++) {
    yts[y].addEventListener('click', function (e) {
      var id = this.getAttribute('data-yt');
      if (!id || !/^[A-Za-z0-9_-]{11}$/.test(id)) return;
      e.preventDefault();
      var wrap = document.createElement('span');
      wrap.className = 'wide';
      wrap.style.position = 'relative';
      wrap.style.overflow = 'hidden';
      wrap.style.borderRadius = '26px';
      var ifr = document.createElement('iframe');
      ifr.src = 'https://www.youtube-nocookie.com/embed/' + id + '?autoplay=1&rel=0';
      ifr.title = /^en\b/.test(document.documentElement.lang) ? 'Trailer' : 'Tráiler';
      ifr.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
      ifr.allowFullscreen = true;
      ifr.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;border:0;border-radius:26px';
      wrap.appendChild(ifr);
      this.parentNode.replaceChild(wrap, this);
    });
  }
})();
