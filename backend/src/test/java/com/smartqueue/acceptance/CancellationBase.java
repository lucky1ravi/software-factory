package com.smartqueue.acceptance;

import com.fasterxml.jackson.databind.JsonNode;
import com.fasterxml.jackson.databind.ObjectMapper;
import com.smartqueue.model.*;
import com.smartqueue.repo.*;
import com.smartqueue.service.*;
import org.junit.jupiter.api.BeforeEach;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.autoconfigure.web.servlet.AutoConfigureMockMvc;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.http.MediaType;
import org.springframework.jdbc.core.JdbcTemplate;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.MockHttpServletRequestBuilder;

import java.nio.charset.StandardCharsets;
import java.util.*;

import static org.junit.jupiter.api.Assertions.*;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;

/**
 * Shared setup for "ask why a customer cancels". Every test makes its own organization, branch and people.
 * The tables token_cancellation and cancellation_log and their columns are the ones in 05-data-model.md.
 */
@SpringBootTest(properties = {"app.seed-demo=false", "app.ml.enabled=false", "app.require-https-for-reasons=false",
        "app.timezone=Asia/Kolkata", "app.branch-time-zone=Asia/Kolkata",
        "spring.datasource.url=jdbc:h2:mem:acc-cancel;MODE=PostgreSQL;DB_CLOSE_DELAY=-1"})
@AutoConfigureMockMvc
public abstract class CancellationBase {
    protected static final String WAITED = "WAITED_TOO_LONG", PLANS = "PLANS_CHANGED", MISTAKE = "BOOKED_BY_MISTAKE",
            OTHER = "OTHER", NO_REASON = "NO_REASON";

    @Autowired protected MockMvc mvc;
    @Autowired protected AuthService auth;
    @Autowired protected QueueService queue;
    @Autowired protected AppointmentService appointments;
    @Autowired protected UserRepository users;
    @Autowired protected DepartmentRepository depts;
    @Autowired protected ServiceTypeRepository services;
    @Autowired protected CounterRepository counters;
    @Autowired protected TokenRepository tokens;
    @Autowired protected BranchRepository branches;
    @Autowired protected AppointmentRepository appts;
    @Autowired protected JdbcTemplate jdbc;
    protected final ObjectMapper mapper = new ObjectMapper();

    /** One organization with its admin, one branch, one queue and one staffed counter. */
    protected class Org {
        public Organization org;
        public AppUser admin, staff;
        public Branch branch;
        public ServiceType service;
        public String adminJwt, staffJwt;
        public final List<String> branchNames = new ArrayList<>();
    }

    /** A customer and their login. */
    protected record Person(AppUser user, String jwt) {}

    protected record Answer(int status, String body) {}

    protected Org own;

    @BeforeEach void makeOwnOrganization() { own = newOrg(); }

    protected static String unique() { return UUID.randomUUID().toString().substring(0, 12); }

    protected String login(AppUser u) { return (String) auth.login(u.getEmail(), "secret1").get("token"); }

    protected Org newOrg() {
        String n = unique();
        Org o = new Org();
        auth.registerOrganization("Org " + n, "Bank", "a", "1", "Asha Admin", "admin" + n + "@t.com", "secret1");
        o.admin = users.findByEmailIgnoreCase("admin" + n + "@t.com").orElseThrow();
        o.org = o.admin.getOrganization();
        o.branch = branches.findByOrganizationIdOrderByName(o.org.getId()).get(0);
        o.branch.setName("Lakeside " + n);
        o.branch = branches.save(o.branch);
        o.branchNames.add(o.branch.getName());
        o.service = newService(o, o.branch);
        o.staff = auth.newUser("Vik Staff", "staff" + n + "@t.com", null, "secret1", Role.STAFF, o.org);
        Counter c = new Counter();
        c.setOrganization(o.org); c.setBranch(o.branch); c.setNumber(1);
        c.setDepartment(o.service.getDepartment()); c.setStaff(o.staff);
        counters.save(c);
        o.adminJwt = login(o.admin);
        o.staffJwt = login(o.staff);
        return o;
    }

    protected ServiceType newService(Org o, Branch b) {
        Department d = new Department(); d.setOrganization(o.org); d.setBranch(b); d.setName("Accounts " + unique()); d = depts.save(d);
        ServiceType s = new ServiceType(); s.setDepartment(d); s.setName("Deposit " + unique()); s.setPrefix("A"); s.setDefaultServiceMinutes(5);
        return services.save(s);
    }

    protected Branch secondBranch(Org o) {
        Branch b = new Branch(); b.setOrganization(o.org); b.setName("Market Road " + unique());
        b = branches.save(b);
        o.branchNames.add(b.getName());
        return b;
    }

    protected Person newCustomer() {
        AppUser u = auth.newUser("Meera Customer", "c" + unique() + "@t.com", null, "secret1", Role.CUSTOMER, null);
        return new Person(u, login(u));
    }

    protected QueueToken token(Person p, ServiceType s) {
        return queue.issueToken(p.user().getId(), s.getId(), TokenType.WALK_IN, false, null);
    }

    protected QueueToken token(Person p) { return token(p, own.service); }

    // ------------------------------------------------------------ calls

    protected Answer send(MockHttpServletRequestBuilder req, String jwt) throws Exception {
        if (jwt != null) req.header("Authorization", "Bearer " + jwt);
        var r = mvc.perform(req).andReturn().getResponse();
        return new Answer(r.getStatus(), r.getContentAsString(StandardCharsets.UTF_8));
    }

    protected String body(String reason, String note) throws Exception {
        Map<String, String> m = new LinkedHashMap<>();
        if (reason != null) m.put("reason", reason);
        if (note != null) m.put("note", note);
        return mapper.writeValueAsString(m);
    }

    protected MockHttpServletRequestBuilder cancelRequest(Long tokenId, String reason, String note) throws Exception {
        return post("/api/customer/tokens/" + tokenId + "/cancel").contentType(MediaType.APPLICATION_JSON)
                .characterEncoding("UTF-8").content(body(reason, note));
    }

    protected Answer cancel(Person p, QueueToken t, String reason, String note) throws Exception {
        return send(cancelRequest(t.getId(), reason, note), p.jwt());
    }

    /** A new customer of this service takes a token and cancels it. */
    protected QueueToken cancelled(ServiceType s, String reason) throws Exception {
        Person p = newCustomer();
        QueueToken t = token(p, s);
        Answer a = cancel(p, t, reason, null);
        assertEquals(200, a.status(), "cancel should succeed: " + a.body());
        return t;
    }

    protected TokenStatus status(QueueToken t) { return tokens.findById(t.getId()).orElseThrow().getStatus(); }

    // ------------------------------------------------------------ saved data

    private boolean tableExists(String table) {
        Integer n = jdbc.queryForObject("select count(*) from information_schema.tables where lower(table_name) = ?", Integer.class, table);
        return n != null && n > 0;
    }

    /** Rows for one token; none if the table does not exist. */
    protected List<Map<String, Object>> rows(String table, Long tokenId) {
        if (!tableExists(table)) return List.of();
        return jdbc.queryForList("select * from " + table + " where token_id = ?", tokenId);
    }

    protected int allRows(String table) {
        return tableExists(table) ? jdbc.queryForObject("select count(*) from " + table, Integer.class) : 0;
    }

    protected Map<String, Object> savedRow(QueueToken t) {
        List<Map<String, Object>> r = rows("token_cancellation", t.getId());
        assertEquals(1, r.size(), "one saved cancellation expected in token_cancellation for this token");
        return r.get(0);
    }

    /** Stored reason or note; "" when empty. */
    protected static String text(Map<String, Object> row, String column) {
        Object v = row.get(column);
        return v == null ? "" : v.toString();
    }

    protected static String letters(String s) { return s == null ? "" : s.toLowerCase().replaceAll("[^a-z]", ""); }

    protected void assertSaved(QueueToken t, String reason, String note) {
        Map<String, Object> row = savedRow(t);
        assertEquals(letters(reason), letters(text(row, "reason")), "saved reason");
        assertEquals(note == null ? "" : note, text(row, "note"), "saved note");
    }

    // ------------------------------------------------------------ today's counts

    protected JsonNode countsJson(Org o) throws Exception {
        Answer a = send(get("/api/admin/cancellation-counts"), o.adminJwt);
        assertEquals(200, a.status(), "GET /api/admin/cancellation-counts: " + a.body());
        return mapper.readTree(a.body());
    }

    /**
     * The five counts of one branch. The design names no field names, so this accepts a branch identified by its name,
     * with counts either as fields (WAITED_TOO_LONG / waitedTooLong / "Waited too long" ..., and noReason... or none
     * for "No reason given") or as entries {reason, count}, where a missing or null reason means "No reason given".
     */
    protected Map<String, Integer> counts(Org o, Branch branch) throws Exception {
        JsonNode root = countsJson(o);
        JsonNode part = branchPart(root, branch.getName(), o.branchNames);
        assertNotNull(part, "no counts for branch " + branch.getName() + " in " + root);
        Map<String, Integer> out = new HashMap<>();
        collect(part, out);
        assertEquals(Set.of(WAITED, PLANS, MISTAKE, OTHER, NO_REASON), out.keySet(), "all five counts expected in " + part);
        return out;
    }

    protected static Map<String, Integer> five(int waited, int plans, int mistake, int other, int none) {
        return Map.of(WAITED, waited, PLANS, plans, MISTAKE, mistake, OTHER, other, NO_REASON, none);
    }

    private static boolean mentions(JsonNode n, String name) {
        if (n.isTextual()) return n.asText().equals(name);
        if (n.isObject() && n.has(name)) return true;
        for (JsonNode c : n) if (mentions(c, name)) return true;
        return false;
    }

    /** The highest part of the answer that speaks of this branch and of no other one. */
    private static JsonNode branchPart(JsonNode n, String name, List<String> all) {
        if (n.isObject() && n.has(name)) return n.get(name);
        if (!mentions(n, name)) return null;
        if (all.stream().noneMatch(other -> !other.equals(name) && mentions(n, other)) && n.isObject()) return n;
        for (JsonNode c : n) {
            JsonNode found = branchPart(c, name, all);
            if (found != null) return found;
        }
        return null;
    }

    private static String reasonOf(String s) {
        String k = letters(s);
        if (k.equals("waitedtoolong")) return WAITED;
        if (k.equals("planschanged")) return PLANS;
        if (k.equals("bookedbymistake")) return MISTAKE;
        if (k.equals("other")) return OTHER;
        if (k.contains("noreason") || k.equals("none") || k.equals("notgiven")) return NO_REASON;
        return null;
    }

    private static void collect(JsonNode n, Map<String, Integer> out) {
        if (n.isObject()) {
            Integer count = null;
            for (String f : List.of("count", "total", "number", "value", "cancellations", "tokens"))
                if (count == null && n.has(f) && n.get(f).isInt()) count = n.get(f).asInt();
            if (count != null) {
                String reason = null;
                boolean isEntry = n.has("reason") && n.get("reason").isNull();
                if (isEntry) reason = NO_REASON;
                for (JsonNode v : n) if (v.isTextual() && reasonOf(v.asText()) != null) reason = reasonOf(v.asText());
                if (reason != null) out.put(reason, count);
            }
        }
        n.fields().forEachRemaining(e -> {
            String reason = reasonOf(e.getKey());
            if (reason != null && e.getValue().isInt()) out.put(reason, e.getValue().asInt());
        });
        for (JsonNode c : n) collect(c, out);
    }
}
