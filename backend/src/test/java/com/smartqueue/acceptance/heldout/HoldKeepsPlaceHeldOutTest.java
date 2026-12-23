package com.smartqueue.acceptance.heldout;

import com.smartqueue.model.*;
import com.smartqueue.repo.*;
import com.smartqueue.service.*;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest(properties = {"app.seed-demo=false", "app.ml.enabled=false",
        "spring.datasource.url=jdbc:h2:mem:holdplaceheldout;MODE=PostgreSQL;DB_CLOSE_DELAY=-1"})
class HoldKeepsPlaceHeldOutTest {
    @Autowired AuthService auth; @Autowired QueueService queue;
    @Autowired UserRepository users; @Autowired DepartmentRepository depts; @Autowired ServiceTypeRepository services;
    @Autowired CounterRepository counters; @Autowired BranchRepository branches;

    static int seq = 0;
    int customers;
    Organization org; Department dept; ServiceType svc; AppUser staff;

    @BeforeEach void setUp() {
        int n = ++seq;
        auth.registerOrganization("Hold Org " + n, "Bank", "addr", "1", "Admin", "admin" + n + "@t.com", "secret1");
        org = users.findByEmailIgnoreCase("admin" + n + "@t.com").orElseThrow().getOrganization();
        Branch branch = branches.findByOrganizationIdOrderByName(org.getId()).get(0);
        dept = new Department(); dept.setOrganization(org); dept.setBranch(branch); dept.setName("Cash"); dept = depts.save(dept);
        svc = new ServiceType(); svc.setDepartment(dept); svc.setName("Deposit"); svc.setPrefix("D"); svc.setDefaultServiceMinutes(6); svc = services.save(svc);
        staff = auth.newUser("S1", "s1-" + n + "@t.com", null, "secret1", Role.STAFF, org);
        Counter c = new Counter(); c.setOrganization(org); c.setBranch(branch); c.setNumber(1); c.setDepartment(dept); c.setStaff(staff); counters.save(c);
    }

    QueueToken take(TokenType type, boolean priority) {
        AppUser u = auth.newUser("Cust", "c" + (++customers) + "-" + seq + "@t.com", null, "secret1", Role.CUSTOMER, null);
        return queue.issueToken(u.getId(), svc.getId(), type, priority, null);
    }
    QueueToken take() { return take(TokenType.WALK_IN, false); }

    /** Calls the next customer, who must be the expected one. */
    void call(QueueToken expected) { assertEquals(expected.getCode(), queue.callNext(staff.getId()).getCode(), "called customer"); }
    void hold(QueueToken t) { queue.hold(t.getId(), staff.getId()); }
    void skip(QueueToken t) { queue.skip(t.getId(), staff.getId()); }
    void recall(QueueToken t) { queue.recall(t.getId(), staff.getId()); }
    void complete(QueueToken t) { queue.complete(t.getId(), staff.getId()); }

    static List<String> codes(QueueToken... ts) { return Arrays.stream(ts).map(QueueToken::getCode).toList(); }
    List<String> waiting() { return queue.waitingSorted(dept.getId()).stream().map(QueueToken::getCode).toList(); }

    @Test void req_1_a_held_appointment_stays_ahead_of_later_appointments() {
        QueueToken walkIn = take();
        QueueToken first = take(TokenType.APPOINTMENT, true);
        call(first); hold(first);
        QueueToken second = take(TokenType.APPOINTMENT, true);
        recall(first);
        assertEquals(codes(first, second, walkIn), waiting());
    }

    @Test void req_2_b_hold_after_a_skip_keeps_the_place_given_by_the_skip() {
        QueueToken a = take(), b = take();
        call(a); skip(a); recall(a);          // a is now behind b
        QueueToken c = take();
        call(b); hold(b);
        call(a); hold(a);
        recall(a);
        recall(b);
        assertEquals(codes(b, a, c), waiting());
    }
}
