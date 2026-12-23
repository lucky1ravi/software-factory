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
        "spring.datasource.url=jdbc:h2:mem:skipback;MODE=PostgreSQL;DB_CLOSE_DELAY=-1"})
class SkipGoesToBackTest {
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

    @Test void req_2_a_skipped_customer_goes_to_the_back() {
        QueueToken a = take(), b = take(), c = take();
        call(a); skip(a);
        recall(a);
        assertEquals(codes(b, c, a), waiting());
    }

    @Test void req_2_b_held_keeps_the_place_and_skipped_goes_to_the_back() {
        QueueToken held = take(), skipped = take(), later = take();
        call(held); hold(held);
        call(skipped); skip(skipped);
        recall(skipped);
        recall(held);
        assertEquals(codes(held, later, skipped), waiting());
    }
}
