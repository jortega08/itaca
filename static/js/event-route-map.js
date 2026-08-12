(function () {
  "use strict";

  var POINT_LABELS = {
    start: "Salida",
    finish: "Llegada",
    water: "Hidratación / Bebedero",
    health: "Punto de salud",
    security: "Seguridad",
    parking: "Parqueadero",
    bathroom: "Baños",
    stage: "Tarima",
    food: "Zona gastronómica",
    meeting: "Punto de encuentro",
    information: "Información",
    other: "Otro",
  };

  function escapeHtml(value) {
    return String(value || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  function pointGlyph(pointType) {
    if (pointType === "start") {
      return "S";
    }
    if (pointType === "finish") {
      return "L";
    }
    return "•";
  }

  function pointPopup(properties) {
    var pointType = properties.point_type || "other";
    var description = properties.description
      ? '<p class="route-map-popup-description">' +
        escapeHtml(properties.description) +
        "</p>"
      : "";

    return (
      '<article class="route-map-popup">' +
      '<p class="route-map-popup-type">' +
      escapeHtml(POINT_LABELS[pointType] || POINT_LABELS.other) +
      "</p>" +
      '<h3 class="route-map-popup-title">' +
      escapeHtml(properties.name) +
      "</h3>" +
      description +
      "</article>"
    );
  }

  function showStatus(statusEl) {
    if (statusEl) {
      statusEl.classList.remove("hidden");
    }
  }

  function initRouteMap() {
    var mapEl = document.querySelector("[data-route-map]");
    if (!mapEl) {
      return;
    }

    var statusEl = document.querySelector("[data-route-map-status]");
    var mapShell = document.querySelector("[data-route-map-shell]");
    if (!window.L || !mapEl.dataset.geojsonUrl) {
      showStatus(statusEl);
      return;
    }

    var routeColor = window
      .getComputedStyle(document.documentElement)
      .getPropertyValue("--color-terracota")
      .trim();
    var map = window.L.map(mapEl, {
      scrollWheelZoom: false,
    });

    window.L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      attribution:
        '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(map);

    fetch(mapEl.dataset.geojsonUrl, {
      headers: { Accept: "application/geo+json, application/json" },
    })
      .then(function (response) {
        if (!response.ok) {
          throw new Error("Route request failed");
        }
        return response.json();
      })
      .then(function (geojson) {
        if (!geojson || !Array.isArray(geojson.features) || !geojson.features.length) {
          throw new Error("Route response has no features");
        }

        var layer = window.L.geoJSON(geojson, {
          style: function (feature) {
            if (feature.properties.feature_type !== "route") {
              return undefined;
            }
            return {
              color: routeColor || "#C65A2E",
              weight: 6,
              opacity: 0.92,
              lineCap: "round",
              lineJoin: "round",
            };
          },
          pointToLayer: function (feature, latlng) {
            var pointType = feature.properties.point_type || "other";
            return window.L.marker(latlng, {
              icon: window.L.divIcon({
                className: "route-map-marker-wrap",
                html:
                  '<span class="route-map-marker route-map-marker-' +
                  escapeHtml(pointType) +
                  '" aria-hidden="true">' +
                  pointGlyph(pointType) +
                  "</span>",
                iconSize: [38, 38],
                iconAnchor: [19, 19],
                popupAnchor: [0, -20],
              }),
              title: feature.properties.name || POINT_LABELS[pointType],
            }).bindPopup(pointPopup(feature.properties), {
              className: "itaca-map-popup",
            });
          },
        }).addTo(map);

        var bounds = layer.getBounds();
        if (bounds.isValid()) {
          map.fitBounds(bounds, { padding: [36, 36], maxZoom: 16 });
        }
      })
      .catch(function () {
        map.remove();
        if (mapShell) {
          mapShell.classList.add("hidden");
        } else {
          mapEl.classList.add("hidden");
        }
        showStatus(statusEl);
      });
  }

  window.addEventListener("DOMContentLoaded", initRouteMap);
})();
