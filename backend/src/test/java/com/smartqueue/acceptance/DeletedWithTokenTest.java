package com.smartqueue.acceptance;

import com.smartqueue.model.*;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/** REQ-10: reason and note live as long as the token record. */
class DeletedWithTokenTest extends CancellationBase {

    @Test void req_10_b_deleting_the_token_record_deletes_reason_and_note() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        assertEquals(200, cancel(p, t, PLANS, "Gone with the token").status());
        assertSaved(t, PLANS, "Gone with the token");
        jdbc.update("delete from queue_token where id = ?", t.getId());
        assertTrue(rows("token_cancellation", t.getId()).isEmpty(), "no copy may stay");
    }
}
