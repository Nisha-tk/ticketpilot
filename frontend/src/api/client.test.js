import { afterEach, expect, test, vi } from "vitest";
import { request } from "./client";

// Pretends to be the backend
function fakeFetch(status, body) {
  const fetch = vi.fn().mockResolvedValue({ ok: status < 400, status, json: async () => body });
  vi.stubGlobal("fetch", fetch);
  return fetch;
}

afterEach(() => vi.unstubAllGlobals());

test("returns data and sends the token", async () => {
  const fetch = fakeFetch(200, { message: "Loaded", data: { id: 1 }, error: null });
  const result = await request("/x", { token: "abc" });
  expect(result.data).toEqual({ id: 1 });
  expect(fetch.mock.calls[0][1].headers.Authorization).toBe("Bearer abc");
});

test("throws the backend's message and code", async () => {
  fakeFetch(409, { message: "Already exists", data: null, error: { code: "TICKET_EXISTS" } });
  await expect(request("/x")).rejects.toMatchObject({
    message: "Already exists", code: "TICKET_EXISTS", status: 409,
  });
});

test("reports when the server is unreachable", async () => {
  vi.stubGlobal("fetch", vi.fn().mockRejectedValue(new Error("down")));
  await expect(request("/x")).rejects.toMatchObject({ code: "NETWORK_ERROR" });
});