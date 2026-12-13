// Map of the photo series on /photos/. Data comes from _includes/trip-map.html.
(function () {
  'use strict';

  var el = document.getElementById('trip-map');
  var dataEl = document.getElementById('trip-map-data');
  if (!el || !dataEl || !window.L) return;

  var albums = JSON.parse(dataEl.textContent);
  if (!albums.length) {
    el.hidden = true;
    return;
  }

  var map = L.map(el, {
    // Don't steal the page scroll: zoom with the buttons, a double-click
    // or a pinch. On phones, one finger scrolls the page, two move the map.
    scrollWheelZoom: false,
    dragging: !L.Browser.mobile,
    worldCopyJump: true,
    minZoom: 1,
    maxZoom: 17
  });

  L.tileLayer('https://tile.openstreetmap.org/{z}/{x}/{y}.png', {
    maxZoom: 19,
    attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>'
  }).addTo(map);

  var pin = L.divIcon({
    className: 'trip-map-pin',
    html: '<span></span>',
    iconSize: [18, 18],
    iconAnchor: [9, 9],
    popupAnchor: [0, -8]
  });

  var clusters = L.markerClusterGroup({
    showCoverageOnHover: false,
    maxClusterRadius: 40,
    spiderfyDistanceMultiplier: 1.6,
    iconCreateFunction: function (cluster) {
      var n = cluster.getChildCount();
      return L.divIcon({
        className: 'trip-map-cluster',
        html: '<span>' + n + '</span>',
        iconSize: [34, 34]
      });
    }
  });

  function esc(s) {
    var d = document.createElement('div');
    d.textContent = s;
    return d.innerHTML;
  }

  albums.forEach(function (a) {
    var html =
      '<a class="trip-map-popup" href="' + esc(a.url) + '">' +
        '<strong>' + esc(a.title) + '</strong>' +
        (a.description && a.description !== a.title ? '<span>' + esc(a.description) + '</span>' : '') +
        '<em>' + a.count + ' photos &rarr;</em>' +
      '</a>';
    L.marker([a.lat, a.lng], { icon: pin, title: a.title, alt: a.title })
      .bindPopup(html, { closeButton: false, autoPanPadding: [50, 50] })
      .addTo(clusters);
  });

  map.addLayer(clusters);

  // Start on where most trips are (Europe today), so far-away places like
  // Phuket don't shrink everything else. A button zooms out to show all.
  function median(xs) {
    var s = xs.slice().sort(function (a, b) { return a - b; });
    return s[Math.floor(s.length / 2)];
  }
  var midLat = median(albums.map(function (a) { return a.lat; }));
  var midLng = median(albums.map(function (a) { return a.lng; }));
  var near = albums.filter(function (a) {
    return Math.abs(a.lat - midLat) < 25 && Math.abs(a.lng - midLng) < 35;
  });
  var all = clusters.getBounds();
  var pad = { padding: [30, 30] };

  if (near.length && near.length < albums.length) {
    map.fitBounds(L.latLngBounds(near.map(function (a) { return [a.lat, a.lng]; })), pad);

    var ShowAll = L.Control.extend({
      options: { position: 'topright' },
      onAdd: function () {
        var btn = L.DomUtil.create('button', 'trip-map-all');
        btn.type = 'button';
        btn.textContent = 'Show all ' + albums.length + ' places';
        L.DomEvent.disableClickPropagation(btn);
        L.DomEvent.on(btn, 'click', function () { map.flyToBounds(all, pad); });
        return btn;
      }
    });
    map.addControl(new ShowAll());
  } else {
    map.fitBounds(all, pad);
  }
})();
