export type CryptoPolicyMode = "classical" | "hybrid-preferred" | "pq-only";

export interface KavachCryptoConfig {
  policy: CryptoPolicyMode;
  kem: { primary: string; hybridWith: string };
  signature: { primary: string; hybridWith: string };
}

export class KavachCrypto {
  constructor(private readonly config: KavachCryptoConfig) {}

  activeKem(): string {
    if (this.config.policy === "pq-only") return this.config.kem.primary;
    if (this.config.policy === "classical") return this.config.kem.hybridWith;
    return `${this.config.kem.hybridWith}+${this.config.kem.primary}`;
  }

  activeSignature(): string {
    if (this.config.policy === "pq-only") return this.config.signature.primary;
    if (this.config.policy === "classical") return this.config.signature.hybridWith;
    return `${this.config.signature.hybridWith}+${this.config.signature.primary}`;
  }
}

export interface ShieldOptions {
  apiKey: string;
  policy?: CryptoPolicyMode;
  baseUrl?: string;
}

export class Shield {
  private readonly baseUrl: string;
  constructor(private readonly options: ShieldOptions) {
    this.baseUrl = (options.baseUrl ?? "http://127.0.0.1:8000").replace(/\/$/, "");
  }

  async authenticate(
    creds: { userId: string },
    device?: { known?: boolean; impossibleTravel?: boolean; tokenFormat?: "hybrid_jwt" | "opaque" }
  ) {
    const res = await fetch(`${this.baseUrl}/api/v1/shield/authenticate`, {
      method: "POST",
      headers: {
        "Content-Type": "application/json",
        Authorization: `Bearer ${this.options.apiKey}`,
      },
      body: JSON.stringify({
        user_id: creds.userId,
        token_format: device?.tokenFormat ?? "hybrid_jwt",
        device_known: device?.known ?? true,
        impossible_travel: device?.impossibleTravel ?? false,
      }),
    });
    if (!res.ok) throw new Error(`Shield error ${res.status}`);
    return res.json();
  }
}
