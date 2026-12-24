package com.smartqueue.acceptance;

import com.smartqueue.model.*;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;

import java.sql.Timestamp;
import java.time.*;
import java.util.Map;

import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

/** REQ-5: nothing changes a reason or note afterwards, and who saved it is recorded. */
class NoChangesTest extends CancellationBase {

    @Test void req_5_a_the_customer_cannot_send_another_reason_or_note() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        assertEquals(200, cancel(p, t, PLANS, "First note").status());
        Answer again = cancel(p, t, WAITED, "Second note");
        assertEquals(409, again.status(), again.body());
        assertSaved(t, PLANS, "First note");
    }

    @Test void req_5_b_admin_and_staff_cannot_change_it() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        assertEquals(200, cancel(p, t, PLANS, "First note").status());
        var change = post("/api/admin/tokens/" + t.getId() + "/cancel").contentType(MediaType.APPLICATION_JSON).content(body(WAITED, "Changed"));
        Answer admin = send(change, own.adminJwt);
        assertTrue(admin.status() >= 400 && admin.status() < 500, "admin is refused: " + admin.status());
        Answer staff = send(cancelRequest(t.getId(), OTHER, "Changed"), own.staffJwt);
        assertEquals(403, staff.status(), staff.body());
        assertSaved(t, PLANS, "First note");
    }

    @Test void req_5_c_the_record_names_account_token_and_time_without_the_note() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        String note = "UNIQUE-NOTE-" + unique();
        Instant before = Instant.now().minusSeconds(60);
        assertEquals(200, cancel(p, t, OTHER, note).status());
        var log = rows("cancellation_log", t.getId());
        assertEquals(1, log.size(), "one entry in cancellation_log");
        Map<String, Object> row = log.get(0);
        assertEquals(p.user().getId().longValue(), ((Number) row.get("account_id")).longValue());
        Instant saved = jdbc.queryForObject("select saved_at from cancellation_log where token_id = ?",
                (rs, i) -> rs.getObject(1, OffsetDateTime.class).toInstant(), t.getId());
        assertTrue(saved.isAfter(before) && saved.isBefore(Instant.now().plusSeconds(60)), "saved_at: " + saved);
        assertFalse(row.toString().contains(note), "the note must not be repeated: " + row);
    }

    @Test void req_5_d_a_refused_change_is_not_recorded() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        assertEquals(200, cancel(p, t, PLANS, null).status());
        var first = rows("cancellation_log", t.getId());
        assertEquals(1, first.size(), "one entry in cancellation_log");
        assertEquals(409, cancel(p, t, WAITED, "Second note").status());
        assertEquals(first.toString(), rows("cancellation_log", t.getId()).toString());
    }

    @Test void req_5_h_the_record_stays_when_the_token_is_deleted() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        assertEquals(200, cancel(p, t, PLANS, "Note").status());
        jdbc.update("delete from queue_token where id = ?", t.getId());
        assertEquals(1, rows("cancellation_log", t.getId()).size(), "the entry in cancellation_log stays");
    }
}
