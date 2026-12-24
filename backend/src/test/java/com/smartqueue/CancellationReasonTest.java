package com.smartqueue;

import com.smartqueue.model.Role;
import com.smartqueue.security.AuthUser;
import com.smartqueue.service.ApiException;
import com.smartqueue.service.QueueService;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.HttpStatus;

import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest(properties = {"app.seed-demo=false", "app.ml.enabled=false",
        "spring.datasource.url=jdbc:h2:mem:reasontest;MODE=PostgreSQL;DB_CLOSE_DELAY=-1"})
class CancellationReasonTest {
    @Autowired QueueService queue;

    @Test void an_unknown_reason_is_refused_without_repeating_it() {
        AuthUser customer = new AuthUser(1L, "meera@t.com", Role.CUSTOMER, null);
        ApiException e = assertThrows(ApiException.class, () -> queue.cancel(1L, customer, "my private words"));
        assertEquals(HttpStatus.BAD_REQUEST, e.status());
        assertEquals("Unknown cancellation reason", e.getMessage());
    }
}
