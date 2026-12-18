import { useEffect, useRef } from "react";
import L from "leaflet";
import "leaflet/dist/leaflet.css";
import "leaflet.markercluster/dist/MarkerCluster.css";
import "leaflet.markercluster/dist/MarkerCluster.Default.css";
import "leaflet.markercluster";
import type { RiskOccurrence, RiskLevel } from "../types";
import { useLang, type Dict } from "../lib/i18n";

import icon2x from "leaflet/dist/images/marker-icon-2x.png";
import icon from "leaflet/dist/images/marker-icon.png";
import shadow from "leaflet/dist/images/marker-shadow.png";

delete (L.Icon.Default.prototype as unknown as { _getIconUrl?: unknown })._getIconUrl;
L.Icon.Default.mergeOptions({
  iconRetinaUrl: icon2x,
  iconUrl: icon,
  shadowUrl: shadow,
});

const SEVERITY_COLOR: Record<RiskLevel, string> = {
  low: "#168254",
  medium: "#b47621",
  high: "#be3636",
};

function createMarker(occurrence: RiskOccurrence, t: Dict): L.CircleMarker {
  const color = SEVERITY_COLOR[occurrence.severity];
  const marker = L.circleMarker([occurrence.lat, occurrence.lng], {
    radius: 7,
    color,
    fillColor: color,
    fillOpacity: 0.75,
    weight: 1,
  });
  marker.bindPopup(
    `<strong>${occurrence.category}</strong><br/>${t.severity}: ${occurrence.severity}<br/>${t.driver}: ${occurrence.driverId}<br/>${new Date(
      occurrence.timestamp
    ).toLocaleString(t.locale)}`
  );
  return marker;
}

export function RiskMap({ occurrences }: { occurrences: RiskOccurrence[] }) {
  const { t } = useLang();
  const containerRef = useRef<HTMLDivElement>(null);
  const mapRef = useRef<L.Map | null>(null);

  useEffect(() => {
    if (!containerRef.current || mapRef.current) return;

    const map = L.map(containerRef.current, {
      center: [-25.73, -53.06],
      zoom: 9,
      scrollWheelZoom: false,
    });
    mapRef.current = map;

    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
      attribution: "&copy; OpenStreetMap",
      maxZoom: 18,
    }).addTo(map);

    return () => {
      map.remove();
      mapRef.current = null;
    };
  }, []);

  useEffect(() => {
    const map = mapRef.current;
    if (!map) return;

    const cluster = (L as unknown as { markerClusterGroup: () => L.LayerGroup }).markerClusterGroup();
    occurrences.forEach((occurrence) => cluster.addLayer(createMarker(occurrence, t)));
    map.addLayer(cluster);

    return () => {
      map.removeLayer(cluster);
    };
  }, [occurrences, t]);

  return (
    <div
      ref={containerRef}
      className="h-full w-full rounded-lg"
      style={{ minHeight: 360 }}
    />
  );
}
