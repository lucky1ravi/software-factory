package com.smartqueue.acceptance;

import com.smartqueue.model.*;
import org.junit.jupiter.api.Test;

import java.time.*;

import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

/** REQ-9: only tokens that customers cancel themselves are counted. */
class WhichAreCountedTest extends CancellationBase {

    private Appointment appointment(Person p) {
        Appointment a = new Appointment();
        a.setOrganization(own.org); a.setBranch(own.branch); a.setService(own.service); a.setCustomer(p.user());
        a.setSlotStart(LocalDateTime.now(ZoneId.of("Asia/Kolkata")).plusMinutes(10));
        a.setStatus(AppointmentStatus.BOOKED);
        return appts.save(a);
    }

    @Test void req_9_a_a_token_from_a_check_in_is_counted() throws Exception {
        Person p = newCustomer();
        QueueToken t = appointments.checkIn(appointment(p).getId(), p.user().getId());
        Answer a = cancel(p, t, WAITED, null);
        assertEquals(200, a.status(), a.body());
        assertEquals(five(1, 0, 0, 0, 0), counts(own, own.branch));
    }

    @Test void req_9_b_midnight_and_staff_cancellations_are_not_counted() throws Exception {
        QueueToken yesterdays = token(newCustomer());
        QueueToken x = tokens.findById(yesterdays.getId()).orElseThrow();
        x.setCreatedAt(Instant.now().minus(Duration.ofDays(1))); tokens.save(x);
        queue.expireOldTokens();
        QueueToken byStaff = token(newCustomer());
        assertEquals(200, send(post("/api/admin/tokens/" + byStaff.getId() + "/cancel"), own.adminJwt).status());
        assertEquals(TokenStatus.CANCELLED, status(yesterdays));
        assertEquals(five(0, 0, 0, 0, 0), counts(own, own.branch));
    }

    @Test void req_9_b_cancelling_by_staff_works_as_before_and_saves_nothing() throws Exception {
        QueueToken t = token(newCustomer());
        Answer a = send(post("/api/admin/tokens/" + t.getId() + "/cancel"), own.adminJwt);
        assertEquals(200, a.status(), a.body());
        assertEquals("CANCELLED", mapper.readTree(a.body()).get("status").asText());
        assertTrue(rows("token_cancellation", t.getId()).isEmpty());
        assertTrue(rows("cancellation_log", t.getId()).isEmpty());
    }

    @Test void req_9_c_cancelling_an_appointment_before_check_in_saves_nothing() throws Exception {
        Person p = newCustomer();
        Appointment appt = appointment(p);
        int saved = allRows("token_cancellation"), logged = allRows("cancellation_log");
        Answer a = send(post("/api/customer/appointments/" + appt.getId() + "/cancel"), p.jwt());
        assertEquals(200, a.status(), a.body());
        assertEquals(AppointmentStatus.CANCELLED, appts.findById(appt.getId()).orElseThrow().getStatus());
        assertEquals(saved, allRows("token_cancellation"));
        assertEquals(logged, allRows("cancellation_log"));
    }
}
