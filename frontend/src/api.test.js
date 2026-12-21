import { afterEach, describe, expect, it, vi } from "vitest";
import { getForecast, getQuality, getSources, getTimeseries, getZones } from "./api";

afterEach(() => vi.restoreAllMocks());

describe("client API du tableau de bord", () => {
  it("construit les routes de lecture attendues", async () => {
    const fetchMock = vi.spyOn(globalThis, "fetch").mockResolvedValue({ ok: true, json: async () => ({}) });
    await getZones();
    await getTimeseries("souss_massa");
    await getForecast("souss_massa", "B");
    await getQuality();
    await getSources();
    expect(fetchMock).toHaveBeenNthCalledWith(1, "/api/zones");
    expect(fetchMock).toHaveBeenNthCalledWith(2, "/api/zones/souss_massa/timeseries");
    expect(fetchMock).toHaveBeenNthCalledWith(3, "/api/zones/souss_massa/forecast?scenario=B");
    expect(fetchMock).toHaveBeenNthCalledWith(4, "/api/quality");
    expect(fetchMock).toHaveBeenNthCalledWith(5, "/api/sources");
  });

  it("signale une erreur HTTP", async () => {
    vi.spyOn(globalThis, "fetch").mockResolvedValue({ ok: false, status: 404 });
    await expect(getTimeseries("inconnue")).rejects.toThrow("API 404");
  });
});
