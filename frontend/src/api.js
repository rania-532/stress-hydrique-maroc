const request = async (path) => {
  const response = await fetch(path);
  if (!response.ok) throw new Error(`API ${response.status}`);
  return response.json();
};

export const getZones = () => request("/api/zones");
export const getTimeseries = (zoneId) => request(`/api/zones/${zoneId}/timeseries`);
export const getForecast = (zoneId, scenario = "A") => request(`/api/zones/${zoneId}/forecast?scenario=${scenario}`);
export const getQuality = () => request("/api/quality");
export const getSources = () => request("/api/sources");
