package com.smartqueue;

import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.client.TestRestTemplate;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatus;

import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;

/** Behind a load balancer the app sees plain HTTP, and must believe the proxy's forwarded protocol. Needs a real server. */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT, properties = {"app.seed-demo=false", "app.ml.enabled=false",
        "spring.datasource.url=jdbc:h2:mem:forwardedtest;MODE=PostgreSQL;DB_CLOSE_DELAY=-1"})
class ForwardedHttpsTest {
    @Autowired TestRestTemplate http;

    @Test void a_reason_passes_the_https_check_only_when_the_proxy_says_https() {
        Map<?, ?> session = http.postForObject("/api/auth/register",
                Map.of("name", "Meera", "email", "meera@t.com", "password", "secret1"), Map.class);
        HttpHeaders headers = new HttpHeaders();
        headers.setBearerAuth((String) session.get("token"));
        var body = Map.of("reason", "OTHER");

        var plain = http.postForEntity("/api/customer/tokens/999/cancel", new HttpEntity<>(body, headers), String.class);
        assertEquals(HttpStatus.BAD_REQUEST, plain.getStatusCode());

        headers.set("X-Forwarded-Proto", "https");
        var forwarded = http.postForEntity("/api/customer/tokens/999/cancel", new HttpEntity<>(body, headers), String.class);
        assertEquals(HttpStatus.NOT_FOUND, forwarded.getStatusCode());       // past the check: there is no such token
    }
}
