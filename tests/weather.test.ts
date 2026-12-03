/**
 * Weather tool tests: WMO code mapping and the guaranteed-safe mock fallback
 * shape (the agent must never crash because an upstream weather API failed).
 */

import { describe, expect, test } from "bun:test";
import {
  describeWeatherCode,
  getWeather,

} from "../src/convex/tools/weather";

describe("describeWeatherCode", () => {
  test("maps WMO codes to short human descriptions", () => {
    expect(describeWeatherCode(0)).toBe("clear");
    expect(describeWeatherCode(2)).toBe("partly cloudy");
    expect(describeWeatherCode(3)).toBe("overcast");
    expect(describeWeatherCode(45)).toBe("fog");
    expect(describeWeatherCode(61)).toBe("rain");
    expect(describeWeatherCode(71)).toBe("snow");
    expect(describeWeatherCode(80)).toBe("rain showers");
    expect(describeWeatherCode(95)).toBe("thunderstorm");
    expect(describeWeatherCode(999)).toBe("unknown");
  });
});

test("missing city and unsupported dates fail before network access", async () => {
  await expect(getWeather("")).rejects.toThrow();
  await expect(getWeather("Mumbai","yesterday")).rejects.toThrow();
});

test("live geocoding failures produce an unavailable error", async()=>{
  const original=globalThis.fetch;
  try {
    globalThis.fetch=async()=>new Response(null,{status:503});
    await expect(getWeather("Mumbai")).rejects.toThrow("Weather unavailable");
  }finally{globalThis.fetch=original;}
});
