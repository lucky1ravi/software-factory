package com.smartqueue.acceptance;

import com.smartqueue.model.*;
import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;

/** REQ-2: an optional note of at most 200 characters. */
class NoteTest extends CancellationBase {

    @Test void req_2_a_a_note_of_200_characters_without_reason_is_saved() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        String note = "n".repeat(200);
        Answer a = cancel(p, t, null, note);
        assertEquals(200, a.status(), a.body());
        assertEquals(TokenStatus.CANCELLED, status(t));
        assertSaved(t, null, note);
    }

    /** An emoji counts as one character. Note: H2 counts it as two in a column's length, so varchar(200) is too short there. */
    @Test void req_2_a_200_emoji_count_as_200_characters() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        String note = "\uD83D\uDE00".repeat(200);
        Answer a = cancel(p, t, OTHER, note);
        assertEquals(200, a.status(), a.body());
        assertSaved(t, OTHER, note);
    }

    @Test void req_2_b_a_note_of_201_characters_is_refused_and_the_token_stays() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        Answer a = cancel(p, t, OTHER, "n".repeat(201));
        assertEquals(400, a.status(), a.body());
        assertTrue(a.body().contains("200"), "the limit is shown: " + a.body());
        assertEquals(TokenStatus.WAITING, status(t));
        assertTrue(rows("token_cancellation", t.getId()).isEmpty());
    }

    @Test void req_2_c_a_note_of_only_spaces_is_no_note() throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p);
        Answer a = cancel(p, t, PLANS, "     ");
        assertEquals(200, a.status(), a.body());
        assertEquals(TokenStatus.CANCELLED, status(t));
        assertSaved(t, PLANS, null);
    }
}
