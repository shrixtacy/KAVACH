FROM node:22-alpine AS base
WORKDIR /app
COPY apps/web/package.json ./apps/web/
RUN npm --prefix apps/web install --legacy-peer-deps || true
COPY apps/web/ ./apps/web/
WORKDIR /app/apps/web
EXPOSE 3000
CMD ["npm", "run", "dev"]
