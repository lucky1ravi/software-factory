package com.smartqueue.acceptance.heldout;

import com.smartqueue.acceptance.CancellationBase;
import com.smartqueue.model.*;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.test.web.server.LocalServerPort;

import java.net.URI;
import java.net.http.*;

import static org.junit.jupiter.api.Assertions.*;

/** A real server behind a load balancer that ends HTTPS and says so in X-Forwarded-Proto. */
@SpringBootTest(webEnvironment = SpringBootTest.WebEnvironment.RANDOM_PORT, properties = {"app.seed-demo=false", "app.ml.enabled=false",
        "app.timezone=Asia/Kolkata", "app.branch-time-zone=Asia/Kolkata",
        "spring.datasource.url=jdbc:h2:mem:acc-proxy;MODE=PostgreSQL;DB_CLOSE_DELAY=-1"})
class HeldOutProxyTest extends CancellationBase {
    @LocalServerPort int port;

    @Test void req_4_c_https_ended_at_a_load_balancer_is_accepted() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        HttpRequest req = HttpRequest.newBuilder(URI.create("http://127.0.0.1:" + port + "/api/customer/tokens/" + t.getId() + "/cancel"))
                .header("Authorization", "Bearer " + p.jwt()).header("Content-Type", "application/json")
                .header("X-Forwarded-Proto", "https")
                .POST(HttpRequest.BodyPublishers.ofString(body(PLANS, "Behind the proxy"))).build();
        HttpResponse<String> res = HttpClient.newHttpClient().send(req, HttpResponse.BodyHandlers.ofString());
        assertEquals(200, res.statusCode(), res.body());
        assertSaved(t, PLANS, "Behind the proxy");
    }
}
