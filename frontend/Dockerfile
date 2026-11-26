FROM node:20-slim

WORKDIR /app

COPY package.json package-lock.json* ./
# Use npm install when no lockfile exists (initial bootstrap);
# use npm ci when package-lock.json is present for reproducible installs.
RUN if [ -f package-lock.json ]; then npm ci; else npm install; fi

COPY . .

CMD ["npm", "run", "dev"]
