# AxeBG CLI in a container. Build from the integrations root so the CLI
# source is in context:
#   docker build -f docker/Dockerfile -t axebg .
FROM node:22-alpine

WORKDIR /app
COPY cli/bin/axebg.mjs /app/axebg.mjs
RUN chmod +x /app/axebg.mjs

# Run as a non-root user; mount your images at /work.
USER node
WORKDIR /work
ENTRYPOINT ["node", "/app/axebg.mjs"]
CMD ["--help"]
