// Click a photo to see it large, with its caption. Arrow keys or the side
// buttons move through the other photos on the page; Escape closes.
(function () {
  var links = Array.prototype.slice.call(document.querySelectorAll('.photos figure a, figure.story-photo a'));
  if (!links.length) return;

  var box = document.createElement('div');
  box.className = 'lightbox';
  box.hidden = true;
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-modal', 'true');
  box.setAttribute('aria-label', 'Photo');
  box.innerHTML =
    '<button type="button" class="lightbox-close" aria-label="Close">×</button>' +
    '<button type="button" class="lightbox-prev" aria-label="Previous photo">‹</button>' +
    '<figure><img alt=""><figcaption></figcaption></figure>' +
    '<button type="button" class="lightbox-next" aria-label="Next photo">›</button>';
  document.body.appendChild(box);

  var img = box.querySelector('img');
  var caption = box.querySelector('figcaption');
  var prev = box.querySelector('.lightbox-prev');
  var next = box.querySelector('.lightbox-next');
  var current = 0;
  var opener = null;

  function show(index) {
    current = (index + links.length) % links.length;
    var link = links[current];
    var thumb = link.querySelector('img');
    var text = link.parentNode.querySelector('figcaption');
    img.src = link.href;
    img.alt = thumb ? thumb.alt : '';
    var words = text ? text.textContent.trim() : (thumb ? thumb.alt : '');
    caption.textContent = words + (links.length > 1 ? (words ? '  ·  ' : '') + (current + 1) + ' of ' + links.length : '');
    prev.hidden = next.hidden = links.length < 2;
  }

  function open(index, from) {
    opener = from;
    show(index);
    box.hidden = false;
    document.documentElement.classList.add('lightbox-open');
    box.querySelector('.lightbox-close').focus();
  }

  function close() {
    box.hidden = true;
    img.removeAttribute('src');
    document.documentElement.classList.remove('lightbox-open');
    if (opener) opener.focus();
  }

  links.forEach(function (link, index) {
    link.addEventListener('click', function (event) {
      if (event.metaKey || event.ctrlKey || event.shiftKey) return; // let people open a new tab
      event.preventDefault();
      open(index, link);
    });
  });
  prev.addEventListener('click', function () { show(current - 1); });
  next.addEventListener('click', function () { show(current + 1); });
  box.querySelector('.lightbox-close').addEventListener('click', close);
  box.addEventListener('click', function (event) { if (event.target === box) close(); });
  document.addEventListener('keydown', function (event) {
    if (box.hidden) return;
    if (event.key === 'Escape') close();
    else if (event.key === 'ArrowLeft') show(current - 1);
    else if (event.key === 'ArrowRight') show(current + 1);
  });
})();
