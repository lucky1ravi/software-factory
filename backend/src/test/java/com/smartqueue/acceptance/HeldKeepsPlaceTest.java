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
        "spring.datasource.url=jdbc:h2:mem:acc_hold;MODE=PostgreSQL;DB_CLOSE_DELAY=-1"})
class HeldKeepsPlaceTest {
    @Autowired AuthService auth; @Autowired QueueService queue;
    @Autowired UserRepository users; @Autowired DepartmentRepository depts; @Autowired ServiceTypeRepository services;
    @Autowired CounterRepository counters; @Autowired BranchRepository branches;

    static int seq = 0;
    int n, customers;
    Organization org; Branch branch; Department dept; ServiceType svc; AppUser staff1, staff2;

    @BeforeEach void setUp() {
        n = ++seq; customers = 0;
        auth.registerOrganization("Hold Org " + n, "Bank", "addr", "1", "Admin", "admin" + n + "@t.com", "secret1");
        org = users.findByEmailIgnoreCase("admin" + n + "@t.com").orElseThrow().getOrganization();
        branch = branches.findByOrganizationIdOrderByName(org.getId()).get(0);
        dept = new Department(); dept.setOrganization(org); dept.setBranch(branch); dept.setName("Cash"); dept = depts.save(dept);
        svc = service(dept, "Deposit", "D");
        staff1 = auth.newUser("S1", "s1-" + n + "@t.com", null, "secret1", Role.STAFF, org);
        staff2 = auth.newUser("S2", "s2-" + n + "@t.com", null, "secret1", Role.STAFF, org);
        counter(dept, 1, staff1); counter(dept, 2, staff2);
    }

    ServiceType service(Department d, String name, String prefix) {
        ServiceType s = new ServiceType(); s.setDepartment(d); s.setName(name); s.setPrefix(prefix); s.setDefaultServiceMinutes(6);
        return services.save(s);
    }
    void counter(Department d, int no, AppUser staff) {
        Counter c = new Counter(); c.setOrganization(org); c.setBranch(branch); c.setNumber(no); c.setDepartment(d); c.setStaff(staff);
        counters.save(c);
    }
    AppUser customer() { int i = ++customers; return auth.newUser("Cust " + i, "c" + i + "-" + n + "@t.com", null, "secret1", Role.CUSTOMER, null); }
    QueueToken take() { return queue.issueToken(customer().getId(), svc.getId(), TokenType.WALK_IN, false, null); }

    /** The waiting list as the counter screen shows it. */
    @SuppressWarnings("unchecked")
    List<String> waiting(AppUser staff) {
        return ((List<Views.StaffTokenView>) queue.staffState(staff.getId()).get("waiting")).stream().map(Views.StaffTokenView::code).toList();
    }
    /** Counter calls the next customer, who must be the expected one. */
    void callExpecting(AppUser staff, QueueToken expected) { assertEquals(expected.getCode(), queue.callNext(staff.getId()).getCode()); }
    void serve(AppUser staff, QueueToken expected) { callExpecting(staff, expected); queue.complete(expected.getId(), staff.getId()); }

    @Test void req_1_a_recalled_customer_is_served_before_those_who_came_later() {
        QueueToken a = take(), b = take(), c = take();
        callExpecting(staff1, a); queue.hold(a.getId(), staff1.getId());
        queue.recall(a.getId(), staff1.getId());
        assertEquals(List.of("D-1", "D-2", "D-3"), waiting(staff1));
        serve(staff1, a); serve(staff1, b); serve(staff1, c);
    }

    @Test void req_1_b_customer_held_during_service_keeps_their_place() {
        QueueToken a = take(), b = take();
        callExpecting(staff1, a); queue.start(a.getId(), staff1.getId()); queue.hold(a.getId(), staff1.getId());
        QueueToken c = take();
        queue.recall(a.getId(), staff1.getId());
        serve(staff1, a); serve(staff1, b); serve(staff1, c);
    }

    @Test void req_1_c_recalled_customer_sees_their_old_place_after_others_were_called() {
        QueueToken a = take(), b = take(), c = take(), d = take();
        serve(staff1, a);
        callExpecting(staff1, b); queue.hold(b.getId(), staff1.getId());
        callExpecting(staff1, c);                                        // served while B is away
        queue.recall(b.getId(), staff1.getId());
        assertEquals(1, queue.view(b).position());
        assertEquals(2, queue.view(d).position());
        callExpecting(staff2, b);
    }

    @Test void req_1_d_held_appointment_customer_keeps_their_place_among_appointments() {
        QueueToken walkIn = take();
        QueueToken first = queue.issueToken(customer().getId(), svc.getId(), TokenType.APPOINTMENT, true, null);
        QueueToken second = queue.issueToken(customer().getId(), svc.getId(), TokenType.APPOINTMENT, true, null);
        callExpecting(staff1, first); queue.hold(first.getId(), staff1.getId());
        queue.recall(first.getId(), staff1.getId());
        serve(staff1, first); serve(staff1, second); serve(staff1, walkIn);
    }
}
