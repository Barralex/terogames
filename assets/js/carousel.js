/* Carousel runtime + click-to-play YouTube trailer for the site.
 * Without JavaScript, .ps:not(.live) and .cf:not(.live) keep item 0 in front,
 * and the trailer cover stays a plain link to the video on YouTube.
 */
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
      ifr.title = 'Tráiler';
      ifr.allow = 'accelerometer; autoplay; clipboard-write; encrypted-media; gyroscope; picture-in-picture';
      ifr.allowFullscreen = true;
      ifr.style.cssText = 'position:absolute;inset:0;width:100%;height:100%;border:0;border-radius:26px';
      wrap.appendChild(ifr);
      this.parentNode.replaceChild(wrap, this);
    });
  }
})();
