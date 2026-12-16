/**
 * AxeBG JavaScript/TypeScript client. Zero dependencies, uses global fetch
 * (Node 18+, browsers, Deno, Bun, edge runtimes).
 */

export type Size =
  | "preview" | "small" | "regular" | "medium" | "hd"
  | "full" | "4k" | "auto" | "50MP";
export type Format = "png" | "jpg" | "webp" | "auto";
export type ImageType = "auto" | "person" | "product" | "car";

export interface RemoveOptions {
  /** Uploaded file: Blob/File, ArrayBuffer, or Uint8Array (multipart). */
  imageFile?: Blob | ArrayBuffer | Uint8Array;
  /** Public http(s) URL of the source image. */
  imageUrl?: string;
  /** Base64 string; a data: prefix is allowed. */
  imageFileB64?: string;
  size?: Size;
  /** Hex (FFFFFF = pure white) or colour name. Omit for transparent. */
  bgColor?: string;
  format?: Format;
  type?: ImageType;
  /** Filename sent with imageFile uploads. Default "image". */
  filename?: string;
}

export interface RemoveResult {
  image: ArrayBuffer;
  headers: Headers;
  creditsCharged: string | null;
  freeCall: string | null;
  width: string | null;
  height: string | null;
}

export interface AxeBGOptions {
  /** Defaults to process.env.AXEBG_API_KEY where available. */
  apiKey?: string;
  baseUrl?: string;
  fetch?: typeof fetch;
}

export class AxeBGError extends Error {
  status: number;
  code: string | null;
  detail: string | null;

  constructor(message: string, status: number, code: string | null, detail: string | null) {
    super(message);
    this.name = "AxeBGError";
    this.status = status;
    this.code = code;
    this.detail = detail;
  }
}

function envKey(): string | undefined {
  const proc = (globalThis as { process?: { env?: Record<string, string | undefined> } }).process;
  return proc && proc.env ? proc.env.AXEBG_API_KEY : undefined;
}

export class AxeBG {
  private apiKey: string | undefined;
  private baseUrl: string;
  private fetchFn: typeof fetch;

  constructor(options: AxeBGOptions = {}) {
    this.apiKey = options.apiKey ?? envKey();
    this.baseUrl = (options.baseUrl ?? "https://axebg.com").replace(/\/+$/, "");
    this.fetchFn = options.fetch ?? globalThis.fetch;
  }

  /** GET /v1/health. No auth needed. */
  async health(): Promise<{ ok: boolean }> {
    return this.getJson("/v1/health", false);
  }

  /** GET /v1/account. Credit balance and free calls remaining. */
  async account(): Promise<unknown> {
    return this.getJson("/v1/account", true);
  }

  /** POST /v1/removebg with exactly one image source. */
  async removeBackground(options: RemoveOptions): Promise<RemoveResult> {
    const sources = [options.imageFile, options.imageUrl, options.imageFileB64]
      .filter((value) => value !== undefined);
    if (sources.length !== 1) {
      throw new Error("Pass exactly one of imageFile, imageUrl, imageFileB64.");
    }
    const params: Record<string, string> = {};
    if (options.size) params.size = options.size;
    if (options.bgColor) params.bg_color = options.bgColor;
    if (options.format) params.format = options.format;
    if (options.type) params.type = options.type;

    let body: BodyInit;
    const headers: Record<string, string> = {};
    if (options.imageFile !== undefined) {
      const form = new FormData();
      for (const [key, value] of Object.entries(params)) form.append(key, value);
      const blob = options.imageFile instanceof Blob
        ? options.imageFile
        : new Blob([options.imageFile as BlobPart]);
      form.append("image_file", blob, options.filename ?? "image");
      body = form;
    } else {
      const payload: Record<string, string> = { ...params };
      if (options.imageUrl) payload.image_url = options.imageUrl;
      if (options.imageFileB64) payload.image_file_b64 = options.imageFileB64;
      body = JSON.stringify(payload);
      headers["Content-Type"] = "application/json";
    }
    const response = await this.request("POST", "/v1/removebg", body, headers, true);
    return {
      image: await response.arrayBuffer(),
      headers: response.headers,
      creditsCharged: response.headers.get("X-Credits-Charged"),
      freeCall: response.headers.get("X-Free-Call"),
      width: response.headers.get("X-Width"),
      height: response.headers.get("X-Height"),
    };
  }

  private async getJson(path: string, auth: boolean): Promise<any> {
    const response = await this.request("GET", path, undefined, {}, auth);
    return response.json();
  }

  private async request(
    method: string,
    path: string,
    body: BodyInit | undefined,
    extraHeaders: Record<string, string>,
    auth: boolean,
  ): Promise<Response> {
    const headers: Record<string, string> = { ...extraHeaders };
    if (auth) {
      if (!this.apiKey) {
        throw new Error("No API key. Set the AXEBG_API_KEY environment variable.");
      }
      headers["X-Api-Key"] = this.apiKey;
    }
    const response = await this.fetchFn(this.baseUrl + path, { method, headers, body });
    if (!response.ok) {
      let title = `AxeBG request failed with HTTP ${response.status}`;
      let code: string | null = null;
      let detail: string | null = null;
      try {
        const data: any = await response.json();
        const first = data && data.errors && data.errors[0];
        if (first) {
          title = first.title ?? title;
          code = first.code ?? null;
          detail = first.detail ?? null;
        }
      } catch {
        // Non-JSON error body: keep the generic title.
      }
      throw new AxeBGError(title, response.status, code, detail);
    }
    return response;
  }
}
