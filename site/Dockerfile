FROM ubuntu:24.04
WORKDIR /app
COPY public/ public/
COPY blood-site /app/blood-site
ENV CONTAINER=1
USER 65532:65532
ENTRYPOINT ["/app/blood-site"]
