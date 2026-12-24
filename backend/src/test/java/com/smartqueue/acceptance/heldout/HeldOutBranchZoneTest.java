package com.smartqueue.acceptance.heldout;

import com.smartqueue.acceptance.CancellationBase;
import com.smartqueue.model.*;
import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;

import java.time.*;

/** The server runs on another zone than the branches. */
@SpringBootTest(properties = {"app.seed-demo=false", "app.ml.enabled=false", "app.require-https-for-reasons=false",
        "app.timezone=UTC", "app.branch-time-zone=Asia/Kolkata",
        "spring.datasource.url=jdbc:h2:mem:acc-zone;MODE=PostgreSQL;DB_CLOSE_DELAY=-1"})
class HeldOutBranchZoneTest extends CancellationBase {

    @Test void req_7_c_today_is_the_branchs_day_not_the_servers() throws Exception {
        QueueToken first = cancelled(own.service, OTHER);
        QueueToken last = cancelled(own.service, MISTAKE);
        ZoneId zone = ZoneId.of("Asia/Kolkata");
        OffsetDateTime midnight = LocalDate.now(zone).atStartOfDay(zone).toOffsetDateTime().withOffsetSameInstant(ZoneOffset.UTC);
        savedRow(first);
        savedRow(last);
        String move = "update token_cancellation set cancelled_at = ? where token_id = ?";
        jdbc.update(move, midnight, first.getId());
        jdbc.update(move, midnight.minusMinutes(1), last.getId());
        org.junit.jupiter.api.Assertions.assertEquals(five(0, 0, 0, 1, 0), counts(own, own.branch));
    }
}
