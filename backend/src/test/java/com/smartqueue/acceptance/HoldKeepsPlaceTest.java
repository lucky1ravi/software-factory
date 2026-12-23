package com.smartqueue.acceptance;

import com.smartqueue.model.*;
import com.smartqueue.repo.*;
import com.smartqueue.service.*;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import java.util.*;
import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest(properties = {"app.seed-demo=false", "app.ml.enabled=false",
        "spring.datasource.url=jdbc:h2:mem:holdplace;MODE=PostgreSQL;DB_CLOSE_DELAY=-1"})
class HoldKeepsPlaceTest {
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

    @Test void req_1_a_recalled_customer_is_called_before_those_who_came_later() {
        QueueToken a = take(), b = take(), c = take(), d = take();
        call(a); hold(a);
        call(b); complete(b);
        recall(a);
        assertEquals(codes(a, c, d), waiting());
        call(a);
    }

    @Test void req_1_b_recalled_customer_sees_nobody_ahead() {
        QueueToken a = take(); take(); take();
        call(a); hold(a);
        recall(a);
        var view = queue.view(a);
        assertEquals(0, view.peopleAhead());
        assertEquals(1, view.position());
    }

    @Test void req_1_c_customer_held_during_service_keeps_the_place() {
        QueueToken a = take(), b = take();
        call(a); queue.start(a.getId(), staff.getId()); hold(a);
        QueueToken c = take();
        recall(a);
        assertEquals(codes(a, b, c), waiting());
    }

    @Test void req_1_d_recalled_customer_stays_behind_a_checked_in_appointment() {
        QueueToken a = take(), b = take();
        call(a); hold(a);
        QueueToken appointment = take(TokenType.APPOINTMENT, true);
        recall(a);
        List<String> now = waiting();
        assertEquals(appointment.getCode(), now.get(0));
        assertTrue(now.containsAll(codes(a, b)));
    }
}
