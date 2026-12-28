package com.smartqueue;

import static org.junit.jupiter.api.Assertions.assertEquals;
import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNull;
import static org.junit.jupiter.api.Assertions.assertThrows;
import static org.junit.jupiter.api.Assertions.assertTrue;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.smartqueue.model.AppUser;
import com.smartqueue.model.Branch;
import com.smartqueue.model.Counter;
import com.smartqueue.model.Department;
import com.smartqueue.model.Organization;
import com.smartqueue.model.QueueToken;
import com.smartqueue.model.Role;
import com.smartqueue.model.ServiceType;
import com.smartqueue.model.TokenStatus;
import com.smartqueue.model.TokenType;
import com.smartqueue.repo.BranchRepository;
import com.smartqueue.repo.CounterRepository;
import com.smartqueue.repo.DepartmentRepository;
import com.smartqueue.repo.NotificationRepository;
import com.smartqueue.repo.ServiceTypeRepository;
import com.smartqueue.repo.TokenRepository;
import com.smartqueue.repo.UserRepository;
import com.smartqueue.security.AuthUser;
import com.smartqueue.security.JwtService;
import com.smartqueue.service.AnalyticsService;
import com.smartqueue.service.ApiException;
import com.smartqueue.service.AppointmentService;
import com.smartqueue.service.AuthService;
import com.smartqueue.service.FeedbackService;
import com.smartqueue.service.PredictionService;
import com.smartqueue.service.QueueService;
import java.time.Duration;
import java.time.Instant;
import java.time.LocalDate;
import java.time.LocalDateTime;
import java.time.LocalTime;
import java.util.function.Consumer;
import org.junit.jupiter.api.BeforeEach;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.MockMvc;

/** One test for each bug in smart-queue.yaml. They decide, and no agent ever sees them. */
@SpringBootTest(properties = {"app.seed-demo=false", "app.ml.enabled=false",
        "spring.datasource.url=jdbc:h2:mem:known;MODE=PostgreSQL;DB_CLOSE_DELAY=-1"})
@AutoConfigureMockMvc
class KnownBugsTest {
    private static int runs = 0;

    @Autowired private MockMvc mvc;
    @Autowired private JwtService jwt;
    @Autowired private AuthService auth;
    @Autowired private QueueService queue;
    @Autowired private PredictionService prediction;
    @Autowired private AnalyticsService analytics;
    @Autowired private FeedbackService feedback;
    @Autowired private AppointmentService appointments;
    @Autowired private UserRepository users;
    @Autowired private BranchRepository branches;
    @Autowired private DepartmentRepository departments;
    @Autowired private ServiceTypeRepository services;
    @Autowired private CounterRepository counters;
    @Autowired private TokenRepository tokens;
    @Autowired private NotificationRepository notifications;

    private int run;
    private Organization organization;
    private Branch branch;
    private Department department;
    private ServiceType service;
    private Counter second;
    private AppUser staff;

    @BeforeEach
    void openABranchWithTwoCounters() {
        run = ++runs;
        String admin = "admin" + run + "@known.com";
        auth.registerOrganization("Known " + run, "Bank", "addr", "1", "Admin", admin, "secret1");
        organization = users.findByEmailIgnoreCase(admin).orElseThrow().getOrganization();
        branch = branches.findByOrganizationIdOrderByName(organization.getId()).get(0);
        department = new Department();
        department.setOrganization(organization);
        department.setBranch(branch);
        department.setName("Cash");
        department = departments.save(department);
        service = new ServiceType();
        service.setDepartment(department);
        service.setName("Deposit");
        service.setPrefix("D");
        service.setDefaultServiceMinutes(6);
        service = services.save(service);
        staff = person("staff", Role.STAFF, organization);
        counter(1, staff);
        second = counter(2, person("other", Role.STAFF, organization));
    }

    @Test
    void placeAfterHold() {
        QueueToken first = take("a");
        take("b");
        take("c");
        queue.callNext(staff.getId());
        queue.hold(first.getId(), staff.getId());
        queue.recall(first.getId(), staff.getId());
        assertEquals(0, ahead(first), "on hold, the customer keeps the place");
        queue.callNext(staff.getId());
        queue.skip(first.getId(), staff.getId());
        queue.recall(first.getId(), staff.getId());
        assertEquals(2, ahead(first), "a customer who didn't come goes to the back");
    }

    @Test
    void oneRating() {
        QueueToken token = served("a");
        Long customer = token.getCustomer().getId();
        feedback.submit(customer, token.getId(), 5, 4, 5, "great");
        // The app or its database may refuse it.
        assertThrows(RuntimeException.class,
                () -> feedback.submit(customer, token.getId(), 1, 1, 1, "again"));
        assertEquals(1, analytics.feedbackSummary(organization.getId()).get("count"));
        assertEquals(4.7, analytics.feedbackSummary(organization.getId()).get("overall"));
    }

    @Test
    void openCounter() {
        for (int i = 1; i <= 16; i++) take("waiting" + i);
        second.setStaff(null);
        second = counters.save(second);
        assertNull(offered(), "it is open already, and nobody works there");
        second.setActive(false);
        second = counters.save(second);
        assertNull(offered(), "nobody works there");
        AppUser gone = person("gone", Role.STAFF, organization);
        gone.setActive(false);
        second.setStaff(users.save(gone));
        second = counters.save(second);
        assertNull(offered(), "that person has left");
        second.setStaff(person("new", Role.STAFF, organization));
        second = counters.save(second);
        assertEquals(second.getId(), offered());
    }

    @Test
    void sharedCounter() {
        second.setDepartment(null);
        counters.save(second);
        assertEquals(2, prediction.activeCounters(department));
        assertEquals(18, prediction.estimate(service, 6).minutes());
    }

    @Test
    void lastSlot() {
        branch.setOpenTime(LocalTime.of(9, 0));
        branch.setCloseTime(LocalTime.of(17, 0));
        branches.save(branch);
        service.setSlotMinutes(45);
        services.save(service);
        LocalDate day = LocalDate.now(prediction.zone()).plusDays(2);
        // A time that doesn't fit may be left out or shown as not available.
        var slots = appointments.slots(service.getId(), day).stream()
                .filter(slot -> Boolean.TRUE.equals(slot.get("available"))).toList();
        assertEquals(10, slots.size());
        assertEquals(day + "T15:45", slots.get(9).get("start"));
        Long customer = person("a", Role.CUSTOMER, null).getId();
        LocalDateTime late = day.atTime(16, 30);
        assertThrows(ApiException.class, () -> appointments.book(customer, service.getId(), late));
        service.setSlotMinutes(30);
        services.save(service);
        assertEquals(16, appointments.slots(service.getId(), day).stream()
                .filter(slot -> Boolean.TRUE.equals(slot.get("available"))).count());
    }

    @Test
    void sameWarning() {
        QueueToken token = take("a");
        change(token, t -> t.setCreatedAt(Instant.now().minus(Duration.ofHours(1))));
        queue.checkDelays();
        queue.checkDelays();
        long warnings = notifications.findTop50ByUserIdOrderByCreatedAtDesc(token.getCustomer().getId())
                .stream().filter(n -> n.getType().equals("DELAYED")).count();
        assertEquals(1, warnings);
    }

    @Test
    void yesterdayOnHold() {
        QueueToken token = take("a");
        queue.callNext(staff.getId());
        queue.hold(token.getId(), staff.getId());
        change(token, t -> t.setCreatedAt(Instant.now().minus(Duration.ofDays(1))));
        queue.expireOldTokens();
        assertFalse(now(token).getStatus().isOpen());
        assertTrue(issue(token.getCustomer()).getId() > token.getId());
    }

    @Test
    void longComment() throws Exception {
        QueueToken token = served("a");
        String comment = "x".repeat(1000);
        String rating = "{\"serviceQuality\": 5, \"waitingExperience\": 5,"
                + " \"staffBehaviour\": 5, \"comment\": \"" + comment + "\"}";
        mvc.perform(post("/api/customer/tokens/" + token.getId() + "/feedback")
                        .header("Authorization", "Bearer " + jwt.issue(token.getCustomer()))
                        .contentType(MediaType.APPLICATION_JSON)
                        .content(rating))
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.comment").value(comment));
    }

    @Test
    void cancelAtTheCounter() {
        QueueToken token = take("a");
        queue.callNext(staff.getId());
        queue.start(token.getId(), staff.getId());
        AppUser owner = token.getCustomer();
        AuthUser customer = new AuthUser(owner.getId(), owner.getEmail(), Role.CUSTOMER, null);
        ApiException refused = assertThrows(ApiException.class, () -> queue.cancel(token.getId(), customer));
        assertEquals(409, refused.status().value());
        assertEquals(TokenStatus.SERVING, now(token).getStatus());
    }

    @Test
    void waitAfterHold() {
        QueueToken token = take("a");
        queue.callNext(staff.getId());
        change(token, t -> {
            t.setCreatedAt(Instant.now().minus(Duration.ofMinutes(30)));
            t.setCalledAt(Instant.now().minus(Duration.ofMinutes(20)));
            t.setFirstCalledAt(t.getCalledAt());
        });
        queue.hold(token.getId(), staff.getId());
        queue.recall(token.getId(), staff.getId());
        queue.callNext(staff.getId());
        queue.complete(token.getId(), staff.getId());
        assertEquals(10, now(token).waitedMinutes());
        assertEquals(10.0, (double) analytics.summary(organization.getId(), null).get("avgWaitMinutes"), 0.1);
    }

    private Object offered() {
        return analytics.recommendations(organization.getId(), null).get(0).get("counterId");
    }

    private Counter counter(int number, AppUser who) {
        Counter counter = new Counter();
        counter.setOrganization(organization);
        counter.setBranch(branch);
        counter.setNumber(number);
        counter.setDepartment(department);
        counter.setStaff(who);
        return counters.save(counter);
    }

    private AppUser person(String name, Role role, Organization where) {
        return auth.newUser(name, name + run + "@known.com", null, "secret1", role, where);
    }

    private QueueToken take(String customer) {
        return issue(person(customer, Role.CUSTOMER, null));
    }

    private QueueToken issue(AppUser customer) {
        return queue.issueToken(customer.getId(), service.getId(), TokenType.WALK_IN, false, null);
    }

    private QueueToken served(String customer) {
        QueueToken token = take(customer);
        queue.callNext(staff.getId());
        return queue.complete(token.getId(), staff.getId());
    }

    private void change(QueueToken token, Consumer<QueueToken> what) {
        QueueToken saved = now(token);
        what.accept(saved);
        tokens.save(saved);
    }

    private QueueToken now(QueueToken token) {
        return tokens.findById(token.getId()).orElseThrow();
    }

    private int ahead(QueueToken token) {
        return queue.view(now(token)).peopleAhead();
    }
}
