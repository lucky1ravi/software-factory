package com.smartqueue.acceptance;

import org.junit.jupiter.api.Test;

import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

/** REQ-8: only admins see the counts. */
class CountsAccessTest extends CancellationBase {

    @Test void req_8_a_an_admin_gets_the_counts() throws Exception {
        cancelled(own.service, OTHER);
        assertEquals(five(0, 0, 0, 1, 0), counts(own, own.branch));
    }

    @Test void req_8_b_staff_customers_and_visitors_are_refused() throws Exception {
        String path = "/api/admin/cancellation-counts";
        assertEquals(403, send(get(path), own.staffJwt).status(), "staff");
        assertEquals(403, send(get(path), newCustomer().jwt()).status(), "customer");
        assertEquals(401, send(get(path), null).status(), "not signed in");
    }
}
