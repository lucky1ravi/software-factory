package com.smartqueue.acceptance;

import com.smartqueue.model.*;
import org.junit.jupiter.api.Test;

import java.time.*;

import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;

/** REQ-7: today's counts for each branch of the admin's organization. */
class TodaysCountsTest extends CancellationBase {

    @Test void req_7_a_each_branch_shows_its_own_counts_with_zeros() throws Exception {
        Branch market = secondBranch(own);
        ServiceType there = newService(own, market);
        cancelled(own.service, WAITED);
        cancelled(own.service, WAITED);
        cancelled(own.service, null);
        cancelled(there, PLANS);
        cancelled(there, MISTAKE);
        cancelled(there, MISTAKE);
        cancelled(there, OTHER);
        assertEquals(five(2, 0, 0, 0, 1), counts(own, own.branch));
        assertEquals(five(0, 1, 2, 1, 0), counts(own, market));
    }

    @Test void req_7_b_a_branch_without_cancellations_shows_five_zeros() throws Exception {
        Branch market = secondBranch(own);
        cancelled(own.service, PLANS);
        assertEquals(five(0, 0, 0, 0, 0), counts(own, market));
    }

    @Test void req_7_c_a_cancellation_at_23_59_yesterday_is_not_counted() throws Exception {
        QueueToken old = cancelled(own.service, WAITED);
        cancelled(own.service, PLANS);
        ZoneId zone = ZoneId.of("Asia/Kolkata");
        OffsetDateTime yesterday = LocalDate.now(zone).minusDays(1).atTime(23, 59).atZone(zone).toOffsetDateTime();
        savedRow(old);
        jdbc.update("update token_cancellation set cancelled_at = ? where token_id = ?", yesterday, old.getId());
        assertEquals(five(0, 1, 0, 0, 0), counts(own, own.branch));
    }

    @Test void req_7_d_another_organization_figures_are_never_returned() throws Exception {
        Org foreign = newOrg();
        cancelled(foreign.service, OTHER);
        cancelled(own.service, PLANS);
        assertEquals(five(0, 1, 0, 0, 0), counts(own, own.branch));
        String all = countsJson(own).toString();
        assertFalse(all.contains(foreign.branch.getName()), all);
        Answer asked = send(get("/api/admin/cancellation-counts")
                .param("organizationId", foreign.org.getId().toString())
                .param("branchId", foreign.branch.getId().toString()), own.adminJwt);
        assertTrue(asked.status() < 500, asked.body());
        assertFalse(asked.body().contains(foreign.branch.getName()), asked.body());
    }
}
