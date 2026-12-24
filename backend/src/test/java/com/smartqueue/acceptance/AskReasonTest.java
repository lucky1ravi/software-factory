package com.smartqueue.acceptance;

import com.smartqueue.model.*;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/** REQ-1: a customer's cancellation carries an optional reason. */
class AskReasonTest extends CancellationBase {

    @Test void req_1_a_cancelling_with_plans_changed_saves_that_reason() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        Answer a = cancel(p, t, PLANS, null);
        assertEquals(200, a.status(), a.body());
        assertEquals(TokenStatus.CANCELLED, status(t));
        assertSaved(t, PLANS, null);
    }

    @Test void req_1_b_cancelling_without_a_reason_counts_as_no_reason_given() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        Answer a = cancel(p, t, null, null);
        assertEquals(200, a.status(), a.body());
        assertEquals(TokenStatus.CANCELLED, status(t));
        assertEquals(five(0, 0, 0, 0, 1), counts(own, own.branch));
    }

    @Test void req_1_b_the_others_move_up_after_a_cancellation() throws Exception {
        Person first = newCustomer(), second = newCustomer();
        QueueToken a = token(first), b = token(second);
        assertEquals(1, queue.positions(own.service.getDepartment().getId()).get(b.getId()));
        assertEquals(200, cancel(first, a, null, null).status());
        assertEquals(0, queue.positions(own.service.getDepartment().getId()).get(b.getId()));
    }

    @Test void req_1_e_a_token_already_being_served_saves_nothing() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        queue.callNext(own.staff.getId());
        queue.start(t.getId(), own.staff.getId());
        Answer a = cancel(p, t, WAITED, "Too slow");
        assertEquals(409, a.status(), a.body());
        assertEquals(TokenStatus.SERVING, status(t));
        assertTrue(rows("token_cancellation", t.getId()).isEmpty(), "nothing may be saved");
        assertTrue(rows("cancellation_log", t.getId()).isEmpty(), "nothing may be recorded");
    }
}
