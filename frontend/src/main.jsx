import React, { useEffect, useRef, useState } from "react";
import { createRoot } from "react-dom/client";
import L from "leaflet";
import Plotly from "plotly.js-dist-min";
import { getForecast, getTimeseries, getZones } from "./api";
import "leaflet/dist/leaflet.css";
import "./style.css";

L.Icon.Default.mergeOptions({
  iconRetinaUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon-2x.png",
  iconUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-icon.png",
  shadowUrl: "https://unpkg.com/leaflet@1.9.4/dist/images/marker-shadow.png",
});

function App() {
  const [zones, setZones] = useState([]);
  const [zoneId, setZoneId] = useState("");
  const [series, setSeries] = useState(null);
  const [forecast, setForecast] = useState(null);
  const [error, setError] = useState("");
  const mapRef = useRef(null);
  const plotRef = useRef(null);

  useEffect(() => {
    getZones().then((items) => { setZones(items); setZoneId(items[0]?.id ?? ""); }).catch((e) => setError(e.message));
  }, []);
  useEffect(() => {
    if (!zoneId) return;
    Promise.all([getTimeseries(zoneId), getForecast(zoneId)]).then(([s, f]) => { setSeries(s); setForecast(f); }).catch((e) => setError(e.message));
  }, [zoneId]);
  useEffect(() => {
    if (!mapRef.current || !zones.length) return;
    const map = L.map(mapRef.current).setView([31.5, -7.5], 5);
    L.tileLayer("https://{s}.tile.openstreetmap.org/{z}/{x}/{y}.png", { attribution: "© OpenStreetMap" }).addTo(map);
    zones.filter((zone) => zone.latitude !== null && zone.longitude !== null).forEach((zone) => L.marker([zone.latitude, zone.longitude]).addTo(map).bindPopup(zone.name));
    return () => map.remove();
  }, [zones]);
  useEffect(() => {
    if (!plotRef.current || !series) return;
    Plotly.newPlot(plotRef.current, [{ x: series.rows.map((row) => row.date), y: series.rows.map((row) => row.ndvi_anom), type: "scatter", mode: "lines", name: "Anomalie NDVI" }], { title: "Anomalie NDVI mensuelle", xaxis: { title: "Date" }, yaxis: { title: "Anomalie" }, autosize: true });
  }, [series]);

  return <main>
    <h1>Stress hydrique au Maroc</h1>
    <p>Consultation des données Gold et des prévisions du Sprint 4.</p>
    <label>Zone <select value={zoneId} onChange={(e) => setZoneId(e.target.value)}>{zones.map((z) => <option key={z.id} value={z.id}>{z.name}</option>)}</select></label>
    {error && <p className="error">{error}</p>}
    <section><h2>Carte des zones</h2><div className="map" ref={mapRef} /></section>
    {series && <section><h2>Série temporelle</h2><p>{series.rows.length} observations Gold pour {series.zone_id}.</p><div className="plot" ref={plotRef} /><pre>{JSON.stringify(series.rows.slice(-3), null, 2)}</pre></section>}
    {forecast && <section><h2>Prévision scénario A</h2><p>{forecast.rows.length} lignes de prévision.</p><pre>{JSON.stringify(forecast.rows.slice(-3), null, 2)}</pre></section>}
  </main>;
}

createRoot(document.getElementById("root")).render(<App />);
