// The two share buttons: the phone's own share menu, and copying the link.
(function () {
  var box = document.querySelector('.share');
  if (!box) return;
  var phone = box.querySelector('.share-phone'), copy = box.querySelector('.share-copy');

  // Only on a touch screen: on a computer the links are easier than its menu.
  if (navigator.share && window.matchMedia('(pointer: coarse)').matches) {
    phone.hidden = false;
    phone.addEventListener('click', function () {
      navigator.share({ title: box.dataset.title, url: box.dataset.url }).catch(function () {});
    });
  }
  if (navigator.clipboard) {
    copy.hidden = false;
    copy.addEventListener('click', function () {
      navigator.clipboard.writeText(box.dataset.url).then(function () {
        copy.textContent = 'Copied!';
        setTimeout(function () { copy.textContent = 'Copy link'; }, 2000);
      }, function () { copy.textContent = 'Could not copy'; });
    });
  }
})();
