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
        "spring.datasource.url=jdbc:h2:mem:acc_hold_more;MODE=PostgreSQL;DB_CLOSE_DELAY=-1"})
class HeldKeepsPlaceHeldOutTest {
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

    @Test void req_1_a_several_held_customers_come_back_in_arrival_order_at_any_counter() {
        QueueToken a = take(), b = take(), c = take();
        callExpecting(staff1, a); queue.hold(a.getId(), staff1.getId());
        callExpecting(staff1, b); queue.hold(b.getId(), staff1.getId());
        queue.recall(b.getId(), staff2.getId());
        queue.recall(a.getId(), staff2.getId());
        assertEquals(List.of("D-1", "D-2", "D-3"), waiting(staff2));
        serve(staff2, a); serve(staff2, b); serve(staff2, c);
    }

    @Test void req_1_c_hold_keeps_the_place_a_skip_gave_and_not_the_arrival_place() {
        QueueToken a = take(), b = take(), c = take();
        callExpecting(staff1, a); queue.skip(a.getId(), staff1.getId());
        queue.recall(a.getId(), staff1.getId());                        // now B, C, A
        serve(staff1, b);
        callExpecting(staff1, c); queue.hold(c.getId(), staff1.getId());
        callExpecting(staff1, a); queue.hold(a.getId(), staff1.getId());
        QueueToken d = take();
        queue.recall(a.getId(), staff1.getId());
        queue.recall(c.getId(), staff1.getId());
        assertEquals(List.of("D-3", "D-1", "D-4"), waiting(staff1));
        serve(staff1, c); serve(staff1, a); serve(staff1, d);
    }
}
