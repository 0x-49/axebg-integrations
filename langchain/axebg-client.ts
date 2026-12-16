/**
 * Minimal AxeBG client shared by the TypeScript agent examples.
 * No dependencies: uses the global fetch (Node 18+).
 * The API key is read from the AXEBG_API_KEY environment variable.
 * Never hardcode a key. Get a key at https://axebg.com/api
 *
 * API contract (see https://axebg.com/api):
 *   POST https://axebg.com/v1/removebg   header X-Api-Key: <key>
 *        exactly one of image_file (multipart), image_file_b64, image_url
 *        size=preview is 0.25MP; size=full is full resolution
 *        returns raw image bytes plus X-Width / X-Height / X-Size headers
 *   GET  https://axebg.com/v1/account    credit balance, same header
 *   GET  https://axebg.com/v1/health     no auth
 *   MCP  https://axebg.com/api/mcp       tools remove_background,
 *                                        get_credits, health
 */

export const AXEBG_BASE_URL = "https://axebg.com";

export type AxeBGSize =
  | "preview"
  | "small"
  | "regular"
  | "medium"
  | "hd"
  | "full"
  | "4k"
  | "auto"
  | "50MP";
export type AxeBGFormat = "png" | "jpg" | "webp" | "auto";
export type AxeBGType = "auto" | "person" | "product" | "car";

export interface RemoveBackgroundInput {
  image_url?: string;
  image_file_b64?: string;
  size?: AxeBGSize;
  format?: AxeBGFormat;
  bg_color?: string;
  type?: AxeBGType;
}

export interface RemoveBackgroundResult {
  size: string;
  format: string;
  width: number | null;
  height: number | null;
  job_id: string | null;
  result_url: string | null;
  result_b64: string;
}

export class AxeBGError extends Error {
  status: number;
  code: string;
  constructor(status: number, code: string, detail: string) {
    super(`AxeBG error ${status} (${code}): ${detail}`);
    this.status = status;
    this.code = code;
  }
}

type FetchFn = typeof fetch;

export interface AxeBGClientOptions {
  apiKey?: string;
  baseUrl?: string;
  fetchFn?: FetchFn;
}

export class AxeBGClient {
  private apiKey: string;
  private baseUrl: string;
  private fetchFn: FetchFn;

  constructor(options: AxeBGClientOptions = {}) {
    this.apiKey = options.apiKey ?? process.env.AXEBG_API_KEY ?? "";
    this.baseUrl = (options.baseUrl ?? AXEBG_BASE_URL).replace(/\/$/, "");
    // Tests inject a mock fetchFn; production code uses global fetch.
    this.fetchFn = options.fetchFn ?? fetch;
  }

  private authHeaders(): Record<string, string> {
    if (!this.apiKey) {
      throw new AxeBGError(
        401,
        "missing_api_key",
        "Set the AXEBG_API_KEY environment variable. Get a key at https://axebg.com/api",
      );
    }
    return { "X-Api-Key": this.apiKey };
  }

  private async raiseForError(res: Response): Promise<void> {
    if (res.ok) return;
    let code = "http_error";
    let detail = res.statusText;
    try {
      const data = (await res.clone().json()) as {
        errors?: Array<{ code?: string; title?: string; detail?: string }>;
      };
      const first = data.errors?.[0];
      if (first) {
        code = first.code ?? code;
        detail = first.detail ?? first.title ?? detail;
      }
    } catch {
      // Non-JSON error body: keep the status text.
    }
    throw new AxeBGError(res.status, code, detail);
  }

  async health(): Promise<unknown> {
    const res = await this.fetchFn(`${this.baseUrl}/v1/health`, { method: "GET" });
    await this.raiseForError(res);
    return res.json();
  }

  async getAccount(): Promise<unknown> {
    const res = await this.fetchFn(`${this.baseUrl}/v1/account`, {
      method: "GET",
      headers: this.authHeaders(),
    });
    await this.raiseForError(res);
    return res.json();
  }

  /**
   * Remove an image background. Exactly one of image_url and
   * image_file_b64 is required. size "preview" (the default) returns
   * a 0.25MP image; use size "full" for full resolution. The cutout
   * is returned as result_b64; decode and save it promptly, and do
   * not rely on result_url as storage.
   */
  async removeBackground(
    input: RemoveBackgroundInput,
  ): Promise<RemoveBackgroundResult> {
    const sources = [input.image_url, input.image_file_b64].filter(Boolean);
    if (sources.length !== 1) {
      throw new Error("Provide exactly one of image_url, image_file_b64.");
    }
    const payload: Record<string, string> = {
      size: input.size ?? "preview",
      format: input.format ?? "png",
      type: input.type ?? "auto",
    };
    if (input.bg_color) payload.bg_color = input.bg_color;
    if (input.image_url) payload.image_url = input.image_url;
    else payload.image_file_b64 = input.image_file_b64 as string;

    const res = await this.fetchFn(`${this.baseUrl}/v1/removebg`, {
      method: "POST",
      headers: { ...this.authHeaders(), "Content-Type": "application/json" },
      body: JSON.stringify(payload),
    });
    await this.raiseForError(res);

    const bytes = Buffer.from(await res.arrayBuffer());
    const intOrNull = (v: string | null): number | null => {
      const n = v === null ? NaN : Number.parseInt(v, 10);
      return Number.isNaN(n) ? null : n;
    };
    return {
      size: res.headers.get("x-size") ?? payload.size,
      format: payload.format,
      width: intOrNull(res.headers.get("x-width")),
      height: intOrNull(res.headers.get("x-height")),
      job_id: res.headers.get("x-job-id"),
      result_url: res.headers.get("x-result-url"),
      result_b64: bytes.toString("base64"),
    };
  }
}
