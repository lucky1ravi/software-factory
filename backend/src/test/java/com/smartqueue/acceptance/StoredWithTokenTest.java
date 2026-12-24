package com.smartqueue.acceptance;

import com.smartqueue.model.*;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/** REQ-4.a and 4.b: reason and note are kept with the cancelled token. */
class StoredWithTokenTest extends CancellationBase {

    @Test void req_4_a_the_stored_record_holds_exactly_the_reason_and_note() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        String note = "My meeting moved, sorry: \"3 pm\" & later";
        assertEquals(200, cancel(p, t, MISTAKE, note).status());
        assertSaved(t, MISTAKE, note);
    }

    @Test void req_4_b_the_same_cancellation_sent_twice_is_counted_once() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        assertEquals(200, cancel(p, t, WAITED, "Long line").status());
        assertEquals(409, cancel(p, t, WAITED, "Long line").status());
        assertSaved(t, WAITED, "Long line");
        assertEquals(five(1, 0, 0, 0, 0), counts(own, own.branch));
    }
}
