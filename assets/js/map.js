// The map: one circle per town, region or shop, with the bottles from there.
// The view, the filters and the search narrow the circles and the cards below.
(function () {
  var holder = document.getElementById('map');
  if (!holder) return;
  var data = JSON.parse(document.getElementById('map-data').textContent);
  var form = document.getElementById('filters');
  var pick = document.getElementById('map-pick');
  var count = document.getElementById('filter-count');
  var notes = Array.prototype.slice.call(document.querySelectorAll('.off-map, .map-key [data-view]'));
  var markers = {};

  function plain(s) {
    return (s || '').normalize('NFD').replace(/[\u0300-\u036f]/g, '').toLowerCase();
  }

  var oils = Array.prototype.slice.call(document.querySelectorAll('#cards .card')).map(function (card) {
    var info = data.oils[card.dataset.oil];
    var names = info.from.concat(info.bought).map(function (id) {
      var s = data.spots[id];
      return s ? s.name + ' ' + (s.place || '') : '';
    });
    return {
      card: card,
      from: info.from,
      bought: info.bought,
      link: card.querySelector('a').getAttribute('href'),
      title: card.querySelector('h2').textContent,
      image: (card.querySelector('img') || {}).src,
      cultivars: card.dataset.cultivars ? card.dataset.cultivars.split('|') : [],
      text: plain([info.text, card.dataset.cultivars].concat(names).join(' '))
    };
  });

  var map = null, layer = null;
  if (window.L) {
    map = L.map(holder, { scrollWheelZoom: false, worldCopyJump: true, minZoom: 1 }).setView([37, -30], 2);
    L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
      maxZoom: 17,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a> contributors'
    }).addTo(map);
    // The page scrolls past the map until somebody clicks on it.
    map.on('click focus', function () { map.scrollWheelZoom.enable(); });
    map.on('blur', function () { map.scrollWheelZoom.disable(); });
    layer = L.markerClusterGroup({
      showCoverageOnHover: false,
      animate: false,
      maxClusterRadius: 38,
      iconCreateFunction: function (cluster) {
        var seen = {};
        cluster.getAllChildMarkers().forEach(function (m) {
          m.options.oils.forEach(function (o) { seen[o.link] = true; });
        });
        return dot(Object.keys(seen).length, 'cluster');
      }
    }).addTo(map);
  } else {
    holder.textContent = 'The map did not load, but all of the bottles are below.';
  }

  function dot(n, kind) {
    var size = Math.round(26 + Math.min(22, Math.sqrt(n) * 4));
    return L.divIcon({
      className: '',
      html: '<div class="map-dot ' + kind + '" style="width:' + size + 'px;height:' + size + 'px">' + n + '</div>',
      iconSize: [size, size]
    });
  }

  function element(tag, text) {
    var e = document.createElement(tag);
    if (text) e.textContent = text;
    return e;
  }

  function popup(spot, here) {
    var box = element('div');
    box.className = 'map-pop';
    var title = element('h3');
    if (spot.url) {
      var a = element('a', spot.place);
      a.href = spot.url;
      title.appendChild(a);
    } else {
      title.textContent = spot.name;
    }
    box.appendChild(title);
    box.appendChild(element('p', (spot.url ? spot.name + ' · ' : '') + (here.length ? here.length + (here.length === 1 ? ' olive oil' : ' olive oils') : 'a place I went')));
    var list = element('ul');
    here.forEach(function (o) {
      var li = element('li'), link = element('a');
      link.href = o.link;
      if (o.image) {
        var img = element('img');
        img.src = o.image;
        img.alt = '';
        link.appendChild(img);
      }
      link.appendChild(element('span', o.title));
      li.appendChild(link);
      list.appendChild(li);
    });
    box.appendChild(list);
    return box;
  }

  function apply() {
    var view = pick.querySelector('input:checked').value;
    var country = form.elements.country.value;
    var producer = form.elements.producer.value;
    var cultivar = form.elements.cultivar.value;
    var words = plain(form.elements.q.value).split(/\s+/).filter(Boolean);
    var spots = {}, shown = 0, total = 0;

    oils.forEach(function (o) {
      var where = o[view].filter(function (id) { return data.spots[id]; });
      // Everything has a card in the first view, even with no place on the map.
      var member = view === 'from' || where.length > 0;
      var match = member &&
        (!country || o.card.dataset.country === country) &&
        (!producer || o.card.dataset.producer === producer) &&
        (!cultivar || o.cultivars.indexOf(cultivar) !== -1) &&
        words.every(function (w) { return o.text.indexOf(w) !== -1; });
      if (member) total += 1;
      o.card.hidden = !match;
      if (!match) return;
      shown += 1;
      where.forEach(function (id) { (spots[id] = spots[id] || []).push(o); });
    });

    // Places I went to that have no bottle listed, unless something is filtered.
    if (view === 'bought' && !country && !producer && !cultivar) {
      Object.keys(data.spots).forEach(function (id) {
        var s = data.spots[id];
        if (s.url && !oils.some(function (o) { return o.bought.indexOf(id) !== -1; }) &&
            words.every(function (w) { return plain(s.name + ' ' + s.place).indexOf(w) !== -1; })) spots[id] = [];
      });
    }

    count.textContent = shown === total ? total + ' olive oils' : shown + ' of ' + total + ' olive oils';
    notes.forEach(function (n) { n.hidden = n.dataset.view !== view; });

    if (!map) return;
    map.closePopup();
    layer.clearLayers();
    var points = [];
    markers = {};
    Object.keys(spots).forEach(function (id) {
      var s = data.spots[id], here = spots[id], name = s.place || s.name;
      points.push([s.lat, s.lng]);
      markers[id] = L.marker([s.lat, s.lng], {
        icon: dot(here.length || '', here.length ? (s.wide ? 'wide' : '') : 'visited'),
        oils: here,
        title: name,
        alt: name + ', ' + here.length
      }).bindPopup(function () { return popup(s, here); }, { maxWidth: 280, minWidth: 220 });
      layer.addLayer(markers[id]);
    });
    if (points.length) map.fitBounds(points, { padding: [40, 40], maxZoom: 8, animate: false });
  }

  // A link such as /map/?view=bought&country=Italy opens with those set.
  var query = new URLSearchParams(window.location.search);
  ['country', 'producer', 'cultivar', 'q'].forEach(function (name) {
    if (query.has(name)) form.elements[name].value = query.get(name);
    if (form.elements[name].selectedIndex === -1) form.elements[name].value = '';
  });
  if (query.get('view') === 'bought') pick.querySelector('[value=bought]').checked = true;

  var wait;
  pick.addEventListener('change', apply);
  // The search box has its own listener. Its change event comes when it loses
  // focus, which is the click on the map, and would close what that click opened.
  form.addEventListener('change', function (e) { if (e.target.name !== 'q') apply(); });
  form.elements.q.addEventListener('input', function () { clearTimeout(wait); wait = setTimeout(apply, 200); });
  form.addEventListener('submit', function (e) { e.preventDefault(); apply(); });
  apply();

  // And &spot=eataly-toronto opens that circle, which is what the links on the
  // place and bottle pages do.
  var spot = markers[query.get('spot')];
  if (spot) {
    // Close enough that it is not in a circle with its neighbors.
    var zoom = data.spots[query.get('spot')].wide ? 8 : 11;
    do { map.setView(spot.getLatLng(), zoom, { animate: false }); zoom += 1; } while (!map.hasLayer(spot) && zoom < 17);
    if (map.hasLayer(spot)) spot.openPopup();
    else layer.zoomToShowLayer(spot, function () { spot.openPopup(); });
  }
})();
