# Simple single-stage build for debugging
FROM node:22

WORKDIR /app

# Copy package files
COPY package.json package-lock.json* ./

# Install dependencies (ignoring local node_modules via .dockerignore)
RUN npm install

# Copy source
COPY . .

# Build
RUN npm run build

# Serve via vite preview (port 4173 by default)
EXPOSE 4173

CMD ["npm", "run", "preview", "--", "--host", "0.0.0.0"]
