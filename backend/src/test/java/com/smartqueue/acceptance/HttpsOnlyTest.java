package com.smartqueue.acceptance;

import com.smartqueue.model.*;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;

import static org.junit.jupiter.api.Assertions.*;

/** REQ-4.c: with nothing set (the live default), a reason or note needs HTTPS. */
@SpringBootTest(properties = {"app.seed-demo=false", "app.ml.enabled=false",
        "app.timezone=Asia/Kolkata", "app.branch-time-zone=Asia/Kolkata",
        "spring.datasource.url=jdbc:h2:mem:acc-https;MODE=PostgreSQL;DB_CLOSE_DELAY=-1"})
class HttpsOnlyTest extends CancellationBase {

    @Test void req_4_c_a_reason_or_note_over_plain_http_is_not_accepted() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        Answer reason = cancel(p, t, PLANS, null);
        assertEquals(400, reason.status(), reason.body());
        Answer note = cancel(p, t, null, "My meeting moved");
        assertEquals(400, note.status(), note.body());
        assertEquals(TokenStatus.WAITING, status(t));
        assertTrue(rows("token_cancellation", t.getId()).isEmpty());
    }

    @Test void req_4_c_a_reason_and_note_over_https_are_accepted() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        Answer a = send(cancelRequest(t.getId(), PLANS, "My meeting moved").secure(true), p.jwt());
        assertEquals(200, a.status(), a.body());
        assertSaved(t, PLANS, "My meeting moved");
    }
}
