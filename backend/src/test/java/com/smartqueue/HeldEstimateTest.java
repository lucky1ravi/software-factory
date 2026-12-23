package com.smartqueue;
import com.smartqueue.model.*;
import com.smartqueue.repo.*;
import com.smartqueue.service.*;
import org.junit.jupiter.api.*;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import static org.junit.jupiter.api.Assertions.*;

@SpringBootTest(properties = {"app.seed-demo=false", "app.ml.enabled=false",
        "spring.datasource.url=jdbc:h2:mem:heldestimate;MODE=PostgreSQL;DB_CLOSE_DELAY=-1"})
class HeldEstimateTest {
    @Autowired AuthService auth; @Autowired QueueService queue;
    @Autowired UserRepository users; @Autowired DepartmentRepository depts; @Autowired ServiceTypeRepository services;
    @Autowired CounterRepository counters; @Autowired BranchRepository branches;

    static int seq = 0;
    int customers;
    ServiceType svc; AppUser staff;

    @BeforeEach void setUp() {
        int n = ++seq;
        auth.registerOrganization("Estimate Org " + n, "Bank", "addr", "1", "Admin", "admin" + n + "@t.com", "secret1");
        Organization org = users.findByEmailIgnoreCase("admin" + n + "@t.com").orElseThrow().getOrganization();
        Branch branch = branches.findByOrganizationIdOrderByName(org.getId()).get(0);
        Department dept = new Department(); dept.setOrganization(org); dept.setBranch(branch); dept.setName("Cash"); dept = depts.save(dept);
        svc = new ServiceType(); svc.setDepartment(dept); svc.setName("Deposit"); svc.setPrefix("D"); svc.setDefaultServiceMinutes(6); svc = services.save(svc);
        staff = auth.newUser("S1", "s1-" + n + "@t.com", null, "secret1", Role.STAFF, org);
        Counter c = new Counter(); c.setOrganization(org); c.setBranch(branch); c.setNumber(1); c.setDepartment(dept); c.setStaff(staff); counters.save(c);
    }

    QueueToken take(TokenType type, boolean priority) {
        AppUser u = auth.newUser("Cust", "c" + (++customers) + "-" + seq + "@t.com", null, "secret1", Role.CUSTOMER, null);
        return queue.issueToken(u.getId(), svc.getId(), type, priority, null);
    }
    QueueToken take() { return take(TokenType.WALK_IN, false); }

    @Test void heldCustomerIsNotEstimatedBehindThoseWhoCameLater() {
        QueueToken a = take(); take(); take();
        queue.callNext(staff.getId());
        assertEquals(0, queue.view(queue.hold(a.getId(), staff.getId())).estimatedWaitMinutes());
    }

    @Test void heldCustomerIsEstimatedBehindACheckedInAppointment() {
        QueueToken a = take(); take();
        queue.callNext(staff.getId());
        QueueToken held = queue.hold(a.getId(), staff.getId());
        take(TokenType.APPOINTMENT, true);
        assertEquals(6, queue.view(held).estimatedWaitMinutes());
    }

    @Test void skippedCustomerIsEstimatedAtTheBack() {
        QueueToken a = take(); take(); take();
        queue.callNext(staff.getId());
        assertEquals(12, queue.view(queue.skip(a.getId(), staff.getId())).estimatedWaitMinutes());
    }
}
