// Narrow the bottle grid by country, producer and olive variety.
(function () {
  var form = document.getElementById('filters');
  var cards = Array.prototype.slice.call(document.querySelectorAll('#cards .card'));
  var count = document.getElementById('filter-count');
  if (!form || !cards.length) return;

  function apply() {
    var country = form.elements.country.value;
    var producer = form.elements.producer.value;
    var cultivar = form.elements.cultivar.value;
    var shown = 0;
    cards.forEach(function (card) {
      var cultivars = card.dataset.cultivars ? card.dataset.cultivars.split('|') : [];
      var match = (!country || card.dataset.country === country) &&
                  (!producer || card.dataset.producer === producer) &&
                  (!cultivar || cultivars.indexOf(cultivar) !== -1);
      card.hidden = !match;
      if (match) shown += 1;
    });
    count.textContent = (country || producer || cultivar)
      ? shown + ' of ' + cards.length + ' bottles'
      : '';
  }

  // A link such as /?producer=43+Ranch#filters opens with the filter set.
  var query = new URLSearchParams(window.location.search);
  ['country', 'producer', 'cultivar'].forEach(function (name) {
    if (query.has(name)) form.elements[name].value = query.get(name);
    if (form.elements[name].selectedIndex === -1) form.elements[name].value = '';
  });

  form.addEventListener('change', apply);
  form.addEventListener('submit', function (e) { e.preventDefault(); });
  apply();
})();
