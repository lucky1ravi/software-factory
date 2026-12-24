package com.smartqueue.acceptance.heldout;

import com.smartqueue.acceptance.CancellationBase;
import com.smartqueue.model.*;
import org.junit.jupiter.api.Test;
import org.junit.jupiter.api.extension.ExtendWith;
import org.springframework.boot.test.system.CapturedOutput;
import org.springframework.boot.test.system.OutputCaptureExtension;

import java.time.*;

import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

@ExtendWith(OutputCaptureExtension.class)
class HeldOutCancellationTest extends CancellationBase {

    @Test void req_1_a_called_held_and_skipped_tokens_keep_their_reason_too() throws Exception {
        Person called = newCustomer();
        QueueToken a = token(called);
        queue.callNext(own.staff.getId());
        assertEquals(200, cancel(called, a, WAITED, null).status());
        assertSaved(a, WAITED, null);

        Person held = newCustomer();
        QueueToken b = token(held);
        queue.callNext(own.staff.getId());
        queue.hold(b.getId(), own.staff.getId());
        assertEquals(200, cancel(held, b, PLANS, null).status());
        assertSaved(b, PLANS, null);

        Person skipped = newCustomer();
        QueueToken c = token(skipped);
        queue.callNext(own.staff.getId());
        queue.skip(c.getId(), own.staff.getId());
        assertEquals(200, cancel(skipped, c, MISTAKE, null).status());
        assertSaved(c, MISTAKE, null);
    }

    @Test void req_1_a_an_unknown_reason_is_refused_and_nothing_changes() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        Answer a = cancel(p, t, "TOO_EXPENSIVE", null);
        assertEquals(400, a.status(), a.body());
        assertEquals(TokenStatus.WAITING, status(t));
        assertTrue(rows("token_cancellation", t.getId()).isEmpty());
    }

    @Test void req_2_b_a_refused_note_is_neither_echoed_nor_logged(CapturedOutput output) throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        String marker = "SECRET-" + unique();
        Answer a = cancel(p, t, null, marker + "x".repeat(201 - marker.length()));
        assertEquals(400, a.status(), a.body());
        assertEquals(TokenStatus.WAITING, status(t));
        assertFalse(a.body().contains(marker), "the answer repeats the note");
        assertFalse(output.getAll().contains(marker), "the log holds the note");
    }

    @Test void req_2_c_300_spaces_are_no_note_and_not_too_long() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        Answer a = cancel(p, t, null, " ".repeat(300));
        assertEquals(200, a.status(), a.body());
        assertSaved(t, null, null);
    }

    @Test void req_5_f_a_correction_outside_the_app_is_possible_and_shows_in_the_counts() throws Exception {
        QueueToken t = cancelled(own.service, WAITED);
        savedRow(t);
        assertEquals(1, jdbc.update("update token_cancellation set reason = null, note = null where token_id = ?", t.getId()));
        assertEquals(five(0, 0, 0, 0, 1), counts(own, own.branch));
    }

    @Test void req_6_b_the_customers_own_token_data_holds_no_note() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        String note = "SECRET-" + unique();
        assertEquals(200, cancel(p, t, PLANS, note).status());
        assertSaved(t, PLANS, note);
        for (String path : new String[]{"/api/customer/tokens/" + t.getId(), "/api/customer/tokens/history", "/api/customer/notifications"}) {
            Answer a = send(get(path), p.jwt());
            assertEquals(200, a.status(), a.body());
            assertFalse(a.body().contains(note), path + " shows the note");
        }
    }

    @Test void req_7_c_the_day_starts_at_midnight_in_the_branch_zone() throws Exception {
        QueueToken first = cancelled(own.service, WAITED);
        QueueToken last = cancelled(own.service, PLANS);
        ZoneId zone = ZoneId.of("Asia/Kolkata");
        OffsetDateTime midnight = LocalDate.now(zone).atStartOfDay(zone).toOffsetDateTime();
        savedRow(first);
        savedRow(last);
        String move = "update token_cancellation set cancelled_at = ? where token_id = ?";
        jdbc.update(move, midnight, first.getId());
        jdbc.update(move, midnight.minusMinutes(1), last.getId());
        assertEquals(five(1, 0, 0, 0, 0), counts(own, own.branch));
    }
}
