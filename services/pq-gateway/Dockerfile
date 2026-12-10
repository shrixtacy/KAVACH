FROM rust:1.83-slim AS builder
WORKDIR /app
COPY Cargo.toml ./
COPY services/pq-gateway/ ./services/pq-gateway/
RUN cargo build --release --package pq-gateway

FROM debian:bookworm-slim
COPY --from=builder /app/target/release/pq-gateway /usr/local/bin/pq-gateway
EXPOSE 443 9100
CMD ["pq-gateway"]
