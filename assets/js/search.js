// Search bottles and places. Every word typed has to appear somewhere in an
// entry; a match in the title or the olives ranks above one in the text.
(function () {
  var input = document.getElementById('search-input');
  var list = document.getElementById('search-results');
  var count = document.getElementById('search-count');
  var intro = count.textContent;
  var entries = [];

  function fold(s) {
    return (s || '').toLowerCase().normalize('NFD').replace(/[\u0300-\u036f]/g, '');
  }

  function run() {
    var q = input.value.trim();
    var words = fold(q).split(/\s+/).filter(Boolean);
    list.textContent = '';
    if (!words.length) { count.textContent = intro; return; }

    var hits = entries.map(function (e) {
      var score = 0;
      for (var i = 0; i < words.length; i++) {
        var w = words[i];
        if (e.head.indexOf(w) !== -1) score += 3;
        else if (e.body.indexOf(w) !== -1) score += 1;
        else return null;
      }
      return { entry: e.entry, score: score };
    }).filter(Boolean).sort(function (a, b) {
      return b.score - a.score || a.entry.title.localeCompare(b.entry.title);
    });

    count.textContent = hits.length === 0 ? 'Nothing found for "' + q + '".'
      : hits.length === 1 ? '1 result' : hits.length + ' results';
    hits.forEach(function (hit) {
      var e = hit.entry;
      var li = document.createElement('li');
      var a = document.createElement('a');
      a.href = e.url;
      var kind = document.createElement('span');
      kind.className = 'eyebrow';
      kind.textContent = e.kind + (e.where ? ' · ' + e.where : '');
      var title = document.createElement('strong');
      title.textContent = e.title;
      var summary = document.createElement('span');
      summary.className = 'result-summary';
      summary.textContent = e.summary || '';
      a.appendChild(kind); a.appendChild(title); a.appendChild(summary);
      li.appendChild(a); list.appendChild(li);
    });
  }

  var fromUrl = new URLSearchParams(window.location.search).get('q');
  if (fromUrl) input.value = fromUrl;
  document.getElementById('search-form').addEventListener('submit', function (ev) { ev.preventDefault(); });
  input.addEventListener('input', run);

  fetch(window.SEARCH_INDEX).then(function (r) { return r.json(); }).then(function (data) {
    entries = data.map(function (e) {
      return {
        entry: e,
        head: fold(e.title + ' ' + e.tags + ' ' + e.where + ' ' + e.kind),
        body: fold(e.summary + ' ' + e.text)
      };
    });
    run();
  }).catch(function () {
    count.textContent = 'The search index could not be loaded.';
  });
})();
