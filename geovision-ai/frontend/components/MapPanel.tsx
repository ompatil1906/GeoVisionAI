"use client";

import { useEffect, useRef } from "react";
import { Map } from "lucide-react";
import type { LatLngBoundsExpression } from "leaflet";

type MapPanelProps = {
  imageUrl?: string;
  maskUrl?: string;
  apiBaseUrl: string;
};

export function MapPanel({ imageUrl, maskUrl, apiBaseUrl }: MapPanelProps) {
  const mapRef = useRef<HTMLDivElement | null>(null);

  useEffect(() => {
    if (!mapRef.current) {
      return;
    }

    let cleanup = () => {};
    let cancelled = false;

    async function initMap() {
      const L = await import("leaflet");
      if (cancelled || !mapRef.current) {
        return;
      }

      mapRef.current.innerHTML = "";
      const map = L.map(mapRef.current, {
        center: [20.5937, 78.9629],
        zoom: 4,
        zoomControl: true,
        attributionControl: true
      });

      L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", {
        maxZoom: 18,
        attribution: "&copy; OpenStreetMap contributors"
      }).addTo(map);

      if (imageUrl) {
        const bounds: LatLngBoundsExpression = [
          [7.8, 68.1],
          [35.7, 97.4]
        ];
        L.imageOverlay(`${apiBaseUrl}${imageUrl}`, bounds, { opacity: 0.82 }).addTo(map);
        if (maskUrl) {
          L.imageOverlay(`${apiBaseUrl}${maskUrl}`, bounds, { opacity: 0.48 }).addTo(map);
        }
        map.fitBounds(bounds);
      }

      cleanup = () => {
        map.remove();
      };
    }

    initMap();
    return () => {
      cancelled = true;
      cleanup();
    };
  }, [apiBaseUrl, imageUrl, maskUrl]);

  return (
    <section className="rounded-lg border border-slate-200 bg-white p-4 shadow-sm">
      <div className="mb-3 flex items-center gap-2 text-slate-950">
        <Map size={20} aria-hidden="true" />
        <h2 className="text-lg font-semibold">Geospatial Overlay</h2>
      </div>
      <div ref={mapRef} className="overflow-hidden rounded-lg border border-slate-200" />
    </section>
  );
}
