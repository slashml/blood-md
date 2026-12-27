FROM ubuntu:24.04
WORKDIR /app
COPY dist/ dist/
COPY blood-web /app/blood-web
ENV BLOOD_WEB_PUBLIC=1
USER 65532:65532
ENTRYPOINT ["/app/blood-web","serve","dist"]
