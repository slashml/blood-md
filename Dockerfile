FROM ubuntu:24.04 AS build
ARG TARGETARCH
RUN test "$TARGETARCH" = amd64 || { echo "Use --platform linux/amd64 for Blood 0.0.23"; exit 1; }
RUN apt-get update && DEBIAN_FRONTEND=noninteractive apt-get install -y --no-install-recommends \
    ca-certificates curl git clang-18 build-essential && rm -rf /var/lib/apt/lists/*
WORKDIR /build
COPY install-linux.sh ./
RUN ./install-linux.sh /opt/blood
ENV PATH="/opt/blood:${PATH}"
COPY sendfile.patch main.blood package.blood workspace.txt build.sh ./
RUN ./build.sh && ./blood-web --help | grep -q Usage

FROM ubuntu:24.04
WORKDIR /app
COPY --from=build /build/blood-web /app/blood-web
COPY index.html hello.html ./
COPY examples/site/ ./examples/site/
ENV BLOOD_WEB_PUBLIC=1 PORT=8080
USER 65532:65532
EXPOSE 8080
ENTRYPOINT ["/app/blood-web"]
CMD ["serve", "examples/site"]
