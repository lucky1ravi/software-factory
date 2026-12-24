# Security checks

The control program ran these checks on a clean machine. No AI takes part.
A change can't go on with a new serious finding.

- New serious findings: 0
- New minor findings: 3
- Serious findings that were there before: 54
- Minor findings that were there before: 87
- Packages in use: 83, new: 0

## New findings

- backend/src/main/resources/static/js/admin.js line 75: HTML is put into the page. Check that all text from people is cleaned first [html-put-into-page]
- backend/src/main/resources/static/js/common.js line 16: Depending on the context, user control data in `Object.assign` can cause web response to include data that it should not have or can lead to a mass assignment vulnerability [insecure-object-assign]
- backend/src/main/resources/static/js/customer.js line 76: HTML is put into the page. Check that all text from people is cleaned first [html-put-into-page]

## New packages

None

## Serious findings from before

- org.apache.tomcat.embed:tomcat-embed-core: 25 serious weak points
- org.springframework:spring-webmvc: 4 serious weak points
- com.fasterxml.jackson.core:jackson-core: 3 serious weak points
- org.springframework:spring-beans: 1 serious weak points
- org.postgresql:postgresql: 3 serious weak points
- org.springframework.data:spring-data-commons: 1 serious weak points
- com.fasterxml.jackson.core:jackson-databind: 5 serious weak points
- io.jsonwebtoken:jjwt-impl: 1 serious weak points
- org.springframework:spring-core: 1 serious weak points
- org.springframework.security:spring-security-web: 1 serious weak points
- org.springframework.security:spring-security-crypto: 1 serious weak points
- org.springframework.boot:spring-boot-autoconfigure: 1 serious weak points
- org.springframework:spring-expression: 1 serious weak points
- org.springframework.boot:spring-boot: 2 serious weak points
- backend/Dockerfile line 12: By not specifying a USER, a program in the container may run as 'root'. This is a security hazard. If an attacker can control a process running as root, they may have control over the container. Ensure that the last USER [missing-user-entrypoint]
- backend/src/main/resources/static/js/common.js line 56: Insecure WebSocket Detected. WebSocket Secure (wss) should be used for all WebSocket connections [detect-insecure-websocket]
- docker-compose.yml line 18: A password, key or token is written into a settings file. Name an environment variable instead [password-in-settings-file]
- ml-service/Dockerfile line 9: By not specifying a USER, a program in the container may run as 'root'. This is a security hazard. If an attacker can control a process running as root, they may have control over the container. Ensure that the last USER [missing-user]

## Accepted by a person

None

## Not checked

- backend/src/main/resources/static/vendor/chart.umd.js couldn't be read fully by the code scanner.
- ml-service/requirements.txt has no exact version for flask, pandas, numpy, scikit-learn, joblib.
