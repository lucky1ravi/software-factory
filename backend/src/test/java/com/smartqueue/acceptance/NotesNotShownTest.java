package com.smartqueue.acceptance;

import com.smartqueue.model.*;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

/** REQ-6: no call returns a note. */
class NotesNotShownTest extends CancellationBase {

    private void assertHidden(String note, String jwt, String... paths) throws Exception {
        for (String path : paths) {
            Answer a = send(get(path), jwt);
            assertEquals(200, a.status(), path + ": " + a.body());
            assertFalse(a.body().contains(note), path + " shows the note");
        }
    }

    @Test void req_6_a_no_admin_screen_gets_the_note() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        String note = "SECRET-" + unique();
        assertEquals(200, cancel(p, t, WAITED, note).status());
        assertSaved(t, WAITED, note);
        assertHidden(note, own.adminJwt, "/api/admin/queues", "/api/admin/customers", "/api/admin/feedback",
                "/api/admin/appointments", "/api/admin/analytics/summary", "/api/admin/analytics/charts",
                "/api/admin/analytics/peak-hours", "/api/admin/analytics/recommendations",
                "/api/admin/analytics/branches", "/api/admin/cancellation-counts");
    }

    @Test void req_6_b_staff_get_the_token_without_the_note() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        queue.callNext(own.staff.getId());          // it is then in this counter's history
        String note = "SECRET-" + unique();
        Answer a = cancel(p, t, OTHER, note);
        assertEquals(200, a.status(), a.body());
        assertFalse(a.body().contains(note), "the answer to the cancel call holds the note");
        assertSaved(t, OTHER, note);
        Answer counter = send(get("/api/staff/counter"), own.staffJwt);
        assertEquals(200, counter.status(), counter.body());
        assertTrue(counter.body().contains(t.getCode()), "the token is in the staff's data");
        assertFalse(counter.body().contains(note), "the staff screen gets the note");
    }

    @Test void req_6_c_another_customer_cannot_ask_for_the_token() throws Exception {
        Person p = newCustomer(), stranger = newCustomer();
        QueueToken t = token(p);
        assertEquals(200, cancel(p, t, PLANS, "Private").status());
        Answer a = send(get("/api/customer/tokens/" + t.getId()), stranger.jwt());
        assertEquals(403, a.status(), a.body());
        assertFalse(a.body().contains("Private"));
    }
}
