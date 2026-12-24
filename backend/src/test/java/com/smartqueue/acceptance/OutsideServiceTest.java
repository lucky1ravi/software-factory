package com.smartqueue.acceptance;

import com.smartqueue.model.*;
import com.smartqueue.service.PredictionService;
import com.sun.net.httpserver.HttpServer;
import org.junit.jupiter.api.AfterAll;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;

import java.io.IOException;
import java.io.UncheckedIOException;
import java.net.InetSocketAddress;
import java.nio.charset.StandardCharsets;
import java.util.List;
import java.util.concurrent.CopyOnWriteArrayList;

import static org.junit.jupiter.api.Assertions.*;

/** REQ-6.d and 6.e: the waiting-time service (the app's only outside service here) never gets reason or note. */
@SpringBootTest(properties = {"app.seed-demo=false", "app.ml.enabled=true", "app.require-https-for-reasons=false",
        "app.timezone=Asia/Kolkata", "app.branch-time-zone=Asia/Kolkata",
        "spring.datasource.url=jdbc:h2:mem:acc-ml;MODE=PostgreSQL;DB_CLOSE_DELAY=-1"})
class OutsideServiceTest extends CancellationBase {
    private static final List<String> RECEIVED = new CopyOnWriteArrayList<>();
    private static final HttpServer STUB = start();
    @Autowired PredictionService prediction;

    private static HttpServer start() {
        try {
            HttpServer s = HttpServer.create(new InetSocketAddress("127.0.0.1", 0), 0);
            s.createContext("/", ex -> {
                RECEIVED.add(ex.getRequestURI() + " " + new String(ex.getRequestBody().readAllBytes(), StandardCharsets.UTF_8));
                byte[] out = "{\"predicted_wait_minutes\": 7}".getBytes(StandardCharsets.UTF_8);
                ex.getResponseHeaders().add("Content-Type", "application/json");
                ex.sendResponseHeaders(200, out.length);
                ex.getResponseBody().write(out);
                ex.close();
            });
            s.start();
            return s;
        } catch (IOException e) { throw new UncheckedIOException(e); }
    }

    @DynamicPropertySource static void url(DynamicPropertyRegistry r) {
        r.add("app.ml.url", () -> "http://127.0.0.1:" + STUB.getAddress().getPort());
    }

    @AfterAll static void stop() { STUB.stop(0); }

    @Test void req_6_d_the_waiting_time_service_gets_no_reason_or_note() throws Exception {
        Person p = newCustomer(), behind = newCustomer();
        QueueToken t = token(p);
        QueueToken other = token(behind);
        RECEIVED.clear();
        String note = "SECRET-" + unique();
        assertEquals(200, cancel(p, t, WAITED, note).status());
        assertSaved(t, WAITED, note);
        queue.view(tokens.findById(other.getId()).orElseThrow());
        token(newCustomer());                       // somebody waits behind: the service is asked
        prediction.retrain();
        assertFalse(RECEIVED.isEmpty(), "the stub service was called");
        String all = String.join("\n", RECEIVED);
        assertFalse(all.contains(note), "the note was sent out");
        assertFalse(letters(all).contains("waitedtoolong"), "the reason was sent out");
    }
}
