(function () {
  function escapeHtml(value) {
    return String(value || "")
      .replace(/&/g, "&amp;")
      .replace(/</g, "&lt;")
      .replace(/>/g, "&gt;")
      .replace(/"/g, "&quot;")
      .replace(/'/g, "&#039;");
  }

  function buildPopup(point) {
    var description = point.short_description
      ? '<p class="map-popup-text">' +
        escapeHtml(point.short_description) +
        "</p>"
      : "";
    var location = point.sector || point.address;
    var locationMarkup = location
      ? '<p class="map-popup-location">' +
        escapeHtml(location) +
        "</p>"
      : "";
    var featuredBadge = point.is_featured
      ? '<span class="map-popup-badge map-popup-badge-featured">Destacado</span>'
      : "";
    var verifiedBadge = point.is_verified
      ? '<span class="map-popup-badge map-popup-badge-verified">Verificado</span>'
      : "";
    var whatsappLink = point.whatsapp_url
      ? '<a href="' +
        escapeHtml(point.whatsapp_url) +
        '" target="_blank" rel="noopener noreferrer">WhatsApp</a>'
      : "";

    return (
      '<article class="map-popup-body">' +
      '<div class="map-popup-badges">' +
      featuredBadge +
      verifiedBadge +
      "</div>" +
      '<p class="map-popup-category">' +
      escapeHtml(point.category) +
      "</p>" +
      '<h3 class="map-popup-title">' +
      escapeHtml(point.name) +
      "</h3>" +
      description +
      locationMarkup +
      '<div class="map-popup-actions">' +
      '<a href="' +
      escapeHtml(point.detail_url) +
      '">Ver lugar</a>' +
      '<a href="' +
      escapeHtml(point.map_url) +
      '" target="_blank" rel="noopener noreferrer">C\u00f3mo llegar</a>' +
      whatsappLink +
      "</div>" +
      "</article>"
    );
  }

  function setEmptyState(emptyEl, isVisible) {
    if (!emptyEl) {
      return;
    }

    emptyEl.classList.toggle("hidden", !isVisible);
  }

  function initPlaceMap() {
    var mapEl = document.querySelector("[data-place-map]");

    if (!mapEl || !window.L) {
      return;
    }

    var pointsUrl = mapEl.dataset.pointsUrl;
    var emptyEl = document.getElementById("place-map-empty");
    var buttons = Array.prototype.slice.call(
      document.querySelectorAll("[data-map-category]")
    );
    var centerLat = Number(mapEl.dataset.centerLat) || 4.5709;
    var centerLng = Number(mapEl.dataset.centerLng) || -74.2973;
    var zoom = Number(mapEl.dataset.zoom) || 5;
    var markerRecords = [];
    var map = window.L.map(mapEl, {
      scrollWheelZoom: false,
    }).setView([centerLat, centerLng], zoom);

    window.L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      maxZoom: 19,
      attribution: '&copy; <a href="https://www.openstreetmap.org/copyright">OpenStreetMap</a>',
    }).addTo(map);

    function applyFilter(categorySlug) {
      var visibleMarkers = [];

      markerRecords.forEach(function (record) {
        var shouldShow = categorySlug === "all" || record.categorySlug === categorySlug;

        if (shouldShow) {
          record.marker.addTo(map);
          visibleMarkers.push(record.marker);
        } else {
          record.marker.removeFrom(map);
        }
      });

      buttons.forEach(function (button) {
        button.setAttribute(
          "aria-pressed",
          button.dataset.mapCategory === categorySlug ? "true" : "false"
        );
      });

      setEmptyState(emptyEl, visibleMarkers.length === 0);
    }

    buttons.forEach(function (button) {
      button.addEventListener("click", function () {
        applyFilter(button.dataset.mapCategory || "all");
      });
    });

    fetch(pointsUrl, {
      headers: {
        Accept: "application/json",
      },
    })
      .then(function (response) {
        if (!response.ok) {
          throw new Error("Map points request failed");
        }

        return response.json();
      })
      .then(function (points) {
        var bounds = [];

        if (!Array.isArray(points) || points.length === 0) {
          setEmptyState(emptyEl, true);
          return;
        }

        points.forEach(function (point) {
          var marker = window.L.circleMarker([point.latitude, point.longitude], {
            radius: point.is_featured ? 9 : 7,
            color: "#ffffff",
            weight: 2,
            fillColor: point.is_verified ? "#2F684F" : "#0D2340",
            fillOpacity: 0.92,
          }).bindPopup(buildPopup(point), {
            className: "itaca-map-popup",
          });

          marker.addTo(map);
          markerRecords.push({
            marker: marker,
            categorySlug: point.category_slug,
          });
          bounds.push([point.latitude, point.longitude]);
        });

        if (bounds.length > 1) {
          map.fitBounds(bounds, {
            padding: [36, 36],
          });
        } else if (bounds.length === 1) {
          map.setView(bounds[0], 14);
        }

        setEmptyState(emptyEl, false);
      })
      .catch(function () {
        setEmptyState(emptyEl, true);
      });
  }

  window.addEventListener("DOMContentLoaded", initPlaceMap);
})();
