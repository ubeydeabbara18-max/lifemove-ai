const COLORS = ["#d62828", "#1d4ed8", "#f77f00", "#6a4c93", "#2a9d8f", "#b5179e", "#4d4d4d"];
const itinerary = window.ITINERARY || [];
const T = window.I18N_MAP || { free: "Free", perPerson: "{price} TL per person", openMaps: "Open in Google Maps" };

// Link that opens the place in Google Maps (new tab)
// It searches by name and city, so Google shows the real place card (reviews, photos, hours).
function googleMapsUrl(stop) {
  const query = T.city ? stop.name + ", " + T.city : stop.lat + "," + stop.lng;
  return "https://www.google.com/maps/search/?api=1&query=" + encodeURIComponent(query);
}

function escapeHtml(text) {
  return String(text).replace(/[&<>"']/g, function (c) {
    return { "&": "&amp;", "<": "&lt;", ">": "&gt;", '"': "&quot;", "'": "&#39;" }[c];
  });
}

function numberIcon(number, color) {
  return L.divIcon({
    className: "num-marker",
    html: '<span style="background:' + color + '">' + number + "</span>",
    iconSize: [28, 28],
    iconAnchor: [14, 14],
    popupAnchor: [0, -14],
  });
}

function hasValidLocation(stop) {
  return (
    typeof stop.lat === "number" && typeof stop.lng === "number" &&
    !Number.isNaN(stop.lat) && !Number.isNaN(stop.lng) &&
    stop.lat >= -90 && stop.lat <= 90 && stop.lng >= -180 && stop.lng <= 180
  );
}

const map = L.map("map");
L.tileLayer("https://tile.openstreetmap.org/{z}/{x}/{y}.png", {
  maxZoom: 19,
  attribution: "&copy; OpenStreetMap contributors",
}).addTo(map);

const markers = {};
const allPoints = [];

itinerary.forEach(function (day, d) {
  const color = COLORS[d % COLORS.length];
  const line = [];

  day.stops.forEach(function (stop, i) {
    if (!hasValidLocation(stop)) {
      return; // skip places without valid coordinates
    }
    const position = [stop.lat, stop.lng];
    line.push(position);
    allPoints.push(position);

    const price = stop.price_tl > 0
      ? T.perPerson.replace("{price}", Math.round(stop.price_tl))
      : T.free;
    const marker = L.marker(position, { icon: numberIcon(i + 1, color) }).addTo(map);
    marker.bindPopup(
      "<strong>" + escapeHtml(stop.name) + "</strong><br>" +
      escapeHtml(stop.start) + " - " + escapeHtml(stop.end) + "<br>" +
      escapeHtml(stop.area) + " &middot; " + escapeHtml(price) +
      '<br><a class="gmaps-link" href="' + googleMapsUrl(stop) + '" target="_blank" rel="noopener noreferrer">' +
      escapeHtml(T.openMaps) + "</a>"
    );
    markers[d + "-" + i] = marker;
  });

  if (line.length > 1) {
    L.polyline(line, { color: color, weight: 4, opacity: 0.7 }).addTo(map);
  }
});

if (allPoints.length > 0) {
  map.fitBounds(allPoints, { padding: [30, 30] });
} else {
  map.setView([41.0082, 28.9784], 11); // Istanbul centre
}

// Colours for the legend dots and the number badges in the list
document.querySelectorAll(".dot").forEach(function (el) {
  el.style.background = COLORS[Number(el.dataset.day) % COLORS.length];
});
document.querySelectorAll(".day").forEach(function (section, d) {
  section.querySelectorAll(".num").forEach(function (badge) {
    badge.style.background = COLORS[d % COLORS.length];
  });
});

// Click a place in the list: move the map to it
document.querySelectorAll(".stop[data-key]").forEach(function (item) {
  item.addEventListener("click", function (event) {
    if (event.target.closest("a, summary")) {
      return; // links and the Details button work on their own
    }
    const marker = markers[item.dataset.key];
    if (!marker) {
      return;
    }
    map.setView(marker.getLatLng(), 15);
    marker.openPopup();
    document.getElementById("map").scrollIntoView({ behavior: "smooth", block: "center" });
  });
});
