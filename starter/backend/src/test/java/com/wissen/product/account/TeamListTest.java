package com.wissen.product.account;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.wissen.product.auth.SignedInUser;
import com.wissen.product.support.ApiTest;
import java.util.List;
import java.util.UUID;
import java.util.concurrent.Callable;
import java.util.concurrent.Executors;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.ResultActions;

/** The list of people page by page, and changing one of them. */
class TeamListTest extends ApiTest {

    private UUID person(SignedInUser admin, String name) {
        UUID id = UUID.randomUUID();
        scope.run(admin.companyId(), () -> accounts.add(id, admin.companyId(),
                id + "@example.com", name, Role.MEMBER, "no password"));
        return id;
    }

    private ResultActions list(SignedInUser admin, String how) throws Exception {
        return api.perform(get("/api/team/page?" + how).with(as(admin)));
    }

    private ResultActions change(SignedInUser admin, UUID user, String name, String role, int version)
            throws Exception {
        return api.perform(put("/api/team/" + user).with(as(admin)).with(csrf())
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"name\":\"%s\",\"role\":\"%s\",\"version\":%d}".formatted(name, role, version)));
    }

    @Test
    void theDatabaseSearchesSortsAndTurnsThePages() throws Exception {
        SignedInUser admin = company("Many");
        for (int n = 10; n < 40; n++) {
            person(admin, "Person " + n);
        }
        list(admin, "search=person&size=10&page=2").andExpect(status().isOk())
                .andExpect(jsonPath("$.rows.length()").value(10))
                .andExpect(jsonPath("$.rows[0].name").value("Person 20"))
                .andExpect(jsonPath("$.found").value(30))
                .andExpect(jsonPath("$.total").value(31));
        list(admin, "search=person&size=10&down=true")
                .andExpect(jsonPath("$.rows[0].name").value("Person 39"));
        list(admin, "role=ADMIN").andExpect(jsonPath("$.found").value(1));
        // Nobody gets thousands at once, and a page that is gone shows the last one.
        list(admin, "size=100000").andExpect(jsonPath("$.size").value(100));
        list(admin, "search=person&size=10&page=2000000000").andExpect(jsonPath("$.page").value(3))
                .andExpect(jsonPath("$.rows.length()").value(10));
        list(admin, "sort=password_hash").andExpect(status().isBadRequest());
    }

    @Test
    void signsThatMeanSomethingToTheDatabaseAreOnlySigns() throws Exception {
        SignedInUser admin = company("Signs");
        person(admin, "Fifty_five 100% \\\\ O'Neil");
        person(admin, "Fiftyxfive");
        for (String typed : List.of("y_f", "0%", "\\", "o'neil")) {
            api.perform(get("/api/team/page").param("search", typed).with(as(admin)))
                    .andExpect(jsonPath("$.found").value(1));
        }
    }

    @Test
    void noOtherCompanyShowsUpInAnyNumber() throws Exception {
        SignedInUser one = company("One");
        SignedInUser two = company("Two");
        UUID theirs = person(two, "Not yours");
        list(one, "").andExpect(jsonPath("$.total").value(1)).andExpect(jsonPath("$.found").value(1));
        list(one, "search=yours").andExpect(jsonPath("$.found").value(0));
        change(one, theirs, "Mine now", "ADMIN", 0).andExpect(status().isNotFound());
        list(user(one.companyId(), Role.MEMBER), "").andExpect(status().isForbidden());
    }

    @Test
    void theSecondOfTwoChangesIsToldAndOverwritesNothing() throws Exception {
        SignedInUser admin = company("Twice");
        UUID asha = person(admin, "Asha");
        change(admin, asha, "Asha Rao", "MEMBER", 0).andExpect(status().isOk())
                .andExpect(jsonPath("$.version").value(1));
        change(admin, asha, "Asha R.", "ADMIN", 0).andExpect(status().isConflict())
                .andExpect(jsonPath("$.current.name").value("Asha Rao"))
                .andExpect(jsonPath("$.current.version").value(1));
        change(admin, asha, "Asha R.", "ADMIN", 1).andExpect(status().isOk());
        api.perform(get("/api/history").with(as(admin))).andExpect(jsonPath("$.length()").value(2))
                .andExpect(jsonPath("$[0].subject").value(
                        asha + "@example.com, name: Asha Rao → Asha R., role: MEMBER → ADMIN"));
    }

    @Test
    void aWrongEntryIsNamedAtItsField() throws Exception {
        SignedInUser admin = company("Fields");
        api.perform(post("/api/team").with(as(admin)).with(csrf()).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"email\":\"nobody\",\"name\":\" \",\"role\":\"MEMBER\",\"temporaryPassword\":\"x\"}"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.fields.name").value("This is missing."))
                .andExpect(jsonPath("$.fields.email").value("This isn't a whole email address."));
        api.perform(post("/api/team").with(as(admin)).with(csrf()).contentType(MediaType.APPLICATION_JSON)
                        .content("{\"email\":\"%s\",\"name\":\"A\",\"role\":\"MEMBER\",\"temporaryPassword\":\"temporary-words-1\"}"
                                .formatted(email(admin))))
                .andExpect(status().isConflict())
                .andExpect(jsonPath("$.fields.email").value("This email address is taken."));
    }

    @Test
    void someoneSwitchedOffCanBeSwitchedOnAgain() throws Exception {
        SignedInUser admin = company("Again");
        UUID asha = person(admin, "Asha");
        for (String what : List.of("deactivate", "deactivate", "activate", "activate")) {
            api.perform(post("/api/team/" + asha + "/" + what).with(as(admin)).with(csrf()))
                    .andExpect(status().isNoContent());
        }
        list(admin, "view=active").andExpect(jsonPath("$.found").value(2));
        // A second click changes nothing, so it's no line in the history.
        api.perform(get("/api/history").with(as(admin))).andExpect(jsonPath("$.length()").value(2));
    }

    @Test
    void twoAdminsWhoSwitchEachOtherOffLeaveOne() throws Exception {
        SignedInUser one = company("Duel");
        SignedInUser two = user(one.companyId(), Role.ADMIN);
        change(one, one.id(), "Me", "MEMBER", 0).andExpect(status().isBadRequest());
        try (var both = Executors.newFixedThreadPool(2)) {
            Callable<Integer> first = () -> off(one, two);
            Callable<Integer> second = () -> off(two, one);
            both.invokeAll(List.of(first, second));
        }
        assertThat(scope.call(one.companyId(), accounts::admins)).isEqualTo(1);
    }

    private int off(SignedInUser actor, SignedInUser other) throws Exception {
        return api.perform(post("/api/team/" + other.id() + "/deactivate").with(as(actor)).with(csrf()))
                .andReturn().getResponse().getStatus();
    }
}
