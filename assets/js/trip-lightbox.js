// Lightbox for photos inside trip posts (cover + {% include trip-photo.html %}).
// No dependencies. Click a photo to open it full screen; arrows / swipe to move,
// Esc or click outside the photo to close.
(function () {
  'use strict';

  var links = Array.prototype.slice.call(
    document.querySelectorAll('.trip-cover a, .trip-photo a')
  );
  if (!links.length) return;

  var items = links.map(function (a) {
    var fig = a.closest('figure');
    var cap = fig && fig.querySelector('figcaption');
    return { src: a.getAttribute('href'), caption: cap ? cap.textContent.trim() : '' };
  });

  var box = document.createElement('div');
  box.className = 'trip-lightbox';
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-modal', 'true');
  box.setAttribute('aria-label', 'Photo viewer');
  box.hidden = true;
  box.innerHTML =
    '<div class="trip-lightbox-counter"></div>' +
    '<button type="button" class="trip-lightbox-close" aria-label="Close (Esc)">&times;</button>' +
    '<button type="button" class="trip-lightbox-prev" aria-label="Previous photo">&#8249;</button>' +
    '<figure><img alt=""><figcaption></figcaption></figure>' +
    '<button type="button" class="trip-lightbox-next" aria-label="Next photo">&#8250;</button>';
  document.body.appendChild(box);

  var img = box.querySelector('img');
  var caption = box.querySelector('figcaption');
  var counter = box.querySelector('.trip-lightbox-counter');
  var prevBtn = box.querySelector('.trip-lightbox-prev');
  var nextBtn = box.querySelector('.trip-lightbox-next');
  var current = 0;
  var lastFocus = null;

  function show(i) {
    current = (i + items.length) % items.length;
    img.src = items[current].src;
    img.alt = items[current].caption || 'Photo ' + (current + 1);
    caption.textContent = items[current].caption;
    counter.textContent = items.length > 1 ? (current + 1) + ' / ' + items.length : '';
  }

  function open(i) {
    lastFocus = document.activeElement;
    show(i);
    box.hidden = false;
    document.documentElement.classList.add('trip-lightbox-open');
    box.querySelector('.trip-lightbox-close').focus();
  }

  function close() {
    box.hidden = true;
    img.removeAttribute('src');
    document.documentElement.classList.remove('trip-lightbox-open');
    if (lastFocus) lastFocus.focus();
  }

  var single = items.length < 2;
  prevBtn.hidden = single;
  nextBtn.hidden = single;

  links.forEach(function (a, i) {
    a.addEventListener('click', function (e) {
      if (e.metaKey || e.ctrlKey || e.shiftKey || e.button !== 0) return; // allow "open in new tab"
      e.preventDefault();
      open(i);
    });
  });

  prevBtn.addEventListener('click', function () { show(current - 1); });
  nextBtn.addEventListener('click', function () { show(current + 1); });
  box.querySelector('.trip-lightbox-close').addEventListener('click', close);
  box.addEventListener('click', function (e) {
    if (e.target === box || e.target.tagName === 'FIGURE') close();
  });

  document.addEventListener('keydown', function (e) {
    if (box.hidden) return;
    if (e.key === 'Escape') close();
    else if (e.key === 'ArrowLeft' && !single) show(current - 1);
    else if (e.key === 'ArrowRight' && !single) show(current + 1);
  });

  var touchX = null;
  box.addEventListener('touchstart', function (e) { touchX = e.touches[0].clientX; }, { passive: true });
  box.addEventListener('touchend', function (e) {
    if (touchX === null || single) return;
    var dx = e.changedTouches[0].clientX - touchX;
    if (Math.abs(dx) > 50) show(current + (dx < 0 ? 1 : -1));
    touchX = null;
  });
})();
