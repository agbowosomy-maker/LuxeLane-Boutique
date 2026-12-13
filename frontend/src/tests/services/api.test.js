import { describe, it, expect, vi, afterEach } from "vitest";
import axios from "axios";

describe("API client", () => {
  afterEach(() => {
    vi.restoreAllMocks();
    vi.resetModules();
  });

  it("creates the API client with the configured base URL", async () => {
    const createSpy = vi.spyOn(axios, "create");

    await import("../../services/api");

    expect(createSpy).toHaveBeenCalledWith(
      expect.objectContaining({
        baseURL: expect.any(String),
      })
    );
  });
});