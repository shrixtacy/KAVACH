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
