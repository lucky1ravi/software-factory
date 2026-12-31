package com.wissen.product.acceptance;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.jayway.jsonpath.JsonPath;
import com.wissen.product.account.Role;
import com.wissen.product.auth.SignedInUser;
import com.wissen.product.support.ApiTest;
import java.time.YearMonth;
import java.time.ZoneOffset;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.stream.IntStream;
import java.util.stream.Stream;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.ResultActions;

/** What no agent has seen: a server where something goes otherwise than usual. */
class JudgeEquipmentTest extends ApiTest {

    private static final String LIST = "/api/equipment/page";

    private ResultActions send(SignedInUser who, String path, String body, String key) throws Exception {
        return api.perform(post(path).with(as(who)).with(csrf()).header("Idempotency-Key", key)
                .contentType(MediaType.APPLICATION_JSON).content(body));
    }

    private ResultActions send(SignedInUser who, String path, String body) throws Exception {
        return send(who, path, body, UUID.randomUUID().toString());
    }

    private static String body(String number, String name) {
        return """
                {"number":"%s","name":"%s","kind":"LAPTOP","note":""}""".formatted(number, name);
    }

    private String add(SignedInUser admin, String number) throws Exception {
        return JsonPath.read(text(send(admin, "/api/equipment", body(number, "ThinkPad"))
                .andExpect(status().isCreated())), "$.id");
    }

    private ResultActions give(SignedInUser admin, String item, SignedInUser to) throws Exception {
        return send(admin, "/api/equipment/" + item + "/give", "{\"userId\":\"" + to.id() + "\"}");
    }

    private ResultActions change(SignedInUser admin, String item, String name, int version) throws Exception {
        return api.perform(put("/api/equipment/" + item).with(as(admin)).with(csrf())
                .contentType(MediaType.APPLICATION_JSON).content("""
                        {"number":"EQ-1","name":"%s","kind":"LAPTOP","note":"","version":%d}""".formatted(name, version)));
    }

    private ResultActions read(SignedInUser who, String path) throws Exception {
        return api.perform(get(path).with(as(who)));
    }

    /** What somebody types goes on as it is: written into the address, a % would be changed. */
    private ResultActions find(SignedInUser who, String path, String typed) throws Exception {
        return api.perform(get(path).param("search", typed).with(as(who)));
    }

    private static String text(ResultActions done) throws Exception {
        return done.andReturn().getResponse().getContentAsString();
    }

    private int version(SignedInUser admin, String item) throws Exception {
        return JsonPath.read(text(read(admin, "/api/equipment/" + item)), "$.version");
    }

    @Test
    void anOldVersionOverwritesNothingAndShowsHowItIsNow() throws Exception {
        SignedInUser admin = company("Versions");
        String item = add(admin, "EQ-1");
        int seen = version(admin, item);
        change(admin, item, "First", seen).andExpect(status().isOk());
        change(admin, item, "Second", seen).andExpect(status().isConflict())
                .andExpect(jsonPath("$.current.name").value("First"));
        read(admin, "/api/equipment/" + item).andExpect(jsonPath("$.name").value("First"));
    }

    @Test
    void theSameCallSentTwiceAddsOneItem() throws Exception {
        SignedInUser admin = company("Twice");
        String key = UUID.randomUUID().toString();
        String first = text(send(admin, "/api/equipment", body("EQ-1", "ThinkPad"), key).andExpect(status().isCreated()));
        String second = text(send(admin, "/api/equipment", body("EQ-1", "ThinkPad"), key).andExpect(status().isCreated()));
        assertThat(second).isEqualTo(first);
        read(admin, LIST).andExpect(jsonPath("$.found").value(1));
    }

    @Test
    void aTakenNumberIsSaidAtItsField() throws Exception {
        SignedInUser admin = company("Numbers");
        add(admin, "EQ-1");
        send(admin, "/api/equipment", body("EQ-1", "Other")).andExpect(status().is4xxClientError())
                .andExpect(jsonPath("$.fields.number").isNotEmpty());
        read(admin, LIST).andExpect(jsonPath("$.found").value(1));
    }

    @Test
    void anEmptyOrTooLongNameIsSaidAtItsField() throws Exception {
        SignedInUser admin = company("Names");
        for (String name : List.of(" ", "x".repeat(101))) {
            send(admin, "/api/equipment", body("EQ-1", name)).andExpect(status().isBadRequest())
                    .andExpect(jsonPath("$.fields.name").isNotEmpty());
        }
    }

    @Test
    void anotherCompanySeesAndChangesNothing() throws Exception {
        SignedInUser admin = company("Mine");
        SignedInUser other = company("Theirs");
        String item = add(admin, "EQ-1");
        read(other, "/api/equipment/" + item).andExpect(status().isNotFound());
        change(other, item, "Stolen", version(admin, item)).andExpect(status().isNotFound());
        give(other, item, other).andExpect(status().isNotFound());
        send(other, "/api/equipment/" + item + "/take-back", "").andExpect(status().isNotFound());
        read(other, LIST).andExpect(jsonPath("$.found").value(0));
        add(other, "EQ-1");
        read(admin, "/api/equipment/" + item).andExpect(jsonPath("$.name").value("ThinkPad"));
    }

    @Test
    void nobodyOfAnotherCompanyGetsAnItem() throws Exception {
        SignedInUser admin = company("Here");
        String item = add(admin, "EQ-1");
        give(admin, item, company("There")).andExpect(status().is4xxClientError());
        read(admin, "/api/equipment/" + item).andExpect(jsonPath("$.holderId").isEmpty());
    }

    @Test
    void anItemThatSomebodyHasGoesToNobodyElse() throws Exception {
        SignedInUser admin = company("Taken");
        SignedInUser first = user(admin.companyId(), Role.MEMBER);
        String item = add(admin, "EQ-1");
        give(admin, item, first).andExpect(status().isNoContent());
        give(admin, item, user(admin.companyId(), Role.MEMBER)).andExpect(status().isConflict());
        read(admin, "/api/equipment/" + item).andExpect(jsonPath("$.holderId").value(first.id().toString()));
    }

    @Test
    void ofTwoAtTheSameMomentOneGetsTheItem() throws Exception {
        SignedInUser admin = company("Race");
        List<SignedInUser> people = Stream.generate(() -> user(admin.companyId(), Role.MEMBER)).limit(6).toList();
        for (int round = 0; round < 5; round++) {
            String item = add(admin, "EQ-" + round);
            List<CompletableFuture<Integer>> tries = people.stream().map(one -> CompletableFuture.supplyAsync(() -> {
                try {
                    return give(admin, item, one).andReturn().getResponse().getStatus();
                } catch (Exception problem) {
                    throw new IllegalStateException(problem);
                }
            })).toList();
            assertThat(tries.stream().map(CompletableFuture::join)).containsOnlyOnce(204)
                    .allMatch(status -> status == 204 || status == 409);
        }
    }

    @Test
    void aMemberChangesNothingAndSeesOnlyTheirOwn() throws Exception {
        SignedInUser admin = company("Members");
        SignedInUser member = user(admin.companyId(), Role.MEMBER);
        String item = add(admin, "EQ-1");
        read(member, LIST).andExpect(status().isForbidden());
        read(member, "/api/equipment/" + item).andExpect(status().isForbidden());
        send(member, "/api/equipment", body("EQ-2", "Mine")).andExpect(status().isForbidden());
        give(member, item, member).andExpect(status().isForbidden());
        read(member, "/api/me/equipment").andExpect(status().isOk()).andExpect(jsonPath("$.found").value(0));
    }

    @Test
    void anItemThatIsntThereIsSaidSo() throws Exception {
        SignedInUser admin = company("Gone");
        read(admin, "/api/equipment/" + add(admin, "EQ-1")).andExpect(status().isOk());
        read(admin, "/api/equipment/" + UUID.randomUUID()).andExpect(status().isNotFound());
        give(admin, UUID.randomUUID().toString(), admin).andExpect(status().isNotFound());
    }

    @Test
    void aLongListComesInPagesAndSignsAreOnlySigns() throws Exception {
        SignedInUser admin = company("Many");
        for (int i = 0; i < 60; i++) {
            add(admin, "EQ-" + (100 + i));
        }
        read(admin, LIST).andExpect(jsonPath("$.found").value(60)).andExpect(jsonPath("$.rows.length()").value(25));
        read(admin, LIST + "?page=99&size=25").andExpect(jsonPath("$.page").value(3))
                .andExpect(jsonPath("$.rows.length()").value(10));
        find(admin, LIST, "%").andExpect(jsonPath("$.found").value(0));
        find(admin, LIST, "_").andExpect(jsonPath("$.found").value(0));
        int most = JsonPath.read(text(read(admin, LIST + "?size=100000")), "$.size");
        assertThat(most).isLessThanOrEqualTo(100);
    }

    @Test
    void everyChangeIsInTheHistory() throws Exception {
        SignedInUser admin = company("Traces");
        String item = add(admin, "EQ-1");
        change(admin, item, "Other", version(admin, item)).andExpect(status().isOk());
        give(admin, item, admin).andExpect(status().isNoContent());
        send(admin, "/api/equipment/" + item + "/take-back", "").andExpect(status().isNoContent());
        read(admin, "/api/history").andExpect(jsonPath("$.length()").value(4));
    }

    @Test
    void theOverviewCountsEveryTimeAndOnlyTheOwnCompany() throws Exception {
        SignedInUser admin = company("Counts");
        SignedInUser other = company("Counts elsewhere");
        give(other, add(other, "EQ-1"), other).andExpect(status().isNoContent());
        String item = add(admin, "EQ-1");
        add(admin, "EQ-2");
        give(admin, item, admin).andExpect(status().isNoContent());
        send(admin, "/api/equipment/" + item + "/take-back", "").andExpect(status().isNoContent());
        give(admin, item, admin).andExpect(status().isNoContent());
        String overview = text(read(admin, "/api/equipment/overview").andExpect(status().isOk())
                .andExpect(jsonPath("$.all").value(2)).andExpect(jsonPath("$.out").value(1)));
        List<Integer> given = JsonPath.read(overview, "$.months[*].given");
        assertThat(given).containsExactly(0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 0, 2);
        YearMonth now = YearMonth.now(ZoneOffset.UTC);
        List<String> months = JsonPath.read(overview, "$.months[*].month");
        assertThat(months).isEqualTo(IntStream.rangeClosed(-11, 0).mapToObj(n -> now.plusMonths(n).toString()).toList());
    }

    @Test
    void whoHadAnItemStartsWithTheNewest() throws Exception {
        SignedInUser admin = company("Remembers");
        String item = add(admin, "EQ-1");
        give(admin, item, admin).andExpect(status().isNoContent());
        send(admin, "/api/equipment/" + item + "/take-back", "").andExpect(status().isNoContent());
        give(admin, item, user(admin.companyId(), Role.MEMBER)).andExpect(status().isNoContent());
        read(admin, "/api/equipment/" + item + "/history").andExpect(jsonPath("$.found").value(2))
                .andExpect(jsonPath("$.rows[0].holder").value("MEMBER")).andExpect(jsonPath("$.rows[0].until").isEmpty())
                .andExpect(jsonPath("$.rows[1].holder").value("ADMIN")).andExpect(jsonPath("$.rows[1].until").isNotEmpty());
    }

    @Test
    void whoHadAnItemIsSearchedAndComesInPages() throws Exception {
        SignedInUser admin = company("Long ago");
        SignedInUser member = user(admin.companyId(), Role.MEMBER);
        String item = add(admin, "EQ-1");
        String had = "/api/equipment/" + item + "/history";
        for (SignedInUser next : List.of(admin, member, admin)) {
            give(admin, item, next).andExpect(status().isNoContent());
            send(admin, "/api/equipment/" + item + "/take-back", "").andExpect(status().isNoContent());
        }
        find(admin, had, "memb").andExpect(jsonPath("$.found").value(1))
                .andExpect(jsonPath("$.rows.length()").value(1)).andExpect(jsonPath("$.rows[0].holder").value("MEMBER"));
        find(admin, had, "%").andExpect(jsonPath("$.found").value(0));
        find(admin, had, "_").andExpect(jsonPath("$.found").value(0));
        read(admin, had + "?size=2&page=2").andExpect(jsonPath("$.found").value(3))
                .andExpect(jsonPath("$.rows.length()").value(1));
        int most = JsonPath.read(text(read(admin, had + "?size=100000")), "$.size");
        assertThat(most).isLessThanOrEqualTo(100);
    }

    @Test
    void whoHadAnItemIsForItsOwnAdmins() throws Exception {
        SignedInUser admin = company("Closed");
        SignedInUser member = user(admin.companyId(), Role.MEMBER);
        String item = add(admin, "EQ-1");
        read(company("Curious"), "/api/equipment/" + item + "/history").andExpect(status().isNotFound());
        read(member, "/api/equipment/" + item + "/history").andExpect(status().isForbidden());
        read(member, "/api/equipment/overview").andExpect(status().isForbidden());
    }
}
