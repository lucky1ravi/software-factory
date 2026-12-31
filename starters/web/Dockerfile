# 1. Build the screens.
FROM node:22-alpine AS screens
WORKDIR /screens
COPY frontend/package.json frontend/package-lock.json ./
RUN npm ci --no-audit --no-fund
COPY frontend .
RUN npm run build

# 2. Build the server, with the screens inside it.
FROM maven:3.9-eclipse-temurin-21 AS server
WORKDIR /server
COPY backend/pom.xml .
RUN mvn -q -B dependency:go-offline
COPY backend/src src
COPY --from=screens /screens/dist src/main/resources/static
RUN mvn -q -B package -DskipTests

# 3. Only Java and the app run, and not as the administrator.
FROM eclipse-temurin:21-jre
RUN useradd --system --uid 10001 app
COPY --from=server /server/target/product-*.jar /app.jar
USER 10001
EXPOSE 8080
ENTRYPOINT ["java", "-jar", "/app.jar"]
