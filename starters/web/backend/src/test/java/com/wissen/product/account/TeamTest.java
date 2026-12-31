package com.wissen.product.account;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.wissen.product.auth.SignedInUser;
import com.wissen.product.data.Once;
import com.wissen.product.support.ApiTest;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.ResultActions;

class TeamTest extends ApiTest {

    private ResultActions add(SignedInUser admin, String email) throws Exception {
        return add(admin, email, UUID.randomUUID().toString());
    }

    private ResultActions add(SignedInUser admin, String email, String key) throws Exception {
        String body = """
                {"email":"%s","name":"Asha","role":"MEMBER","temporaryPassword":"temporary-words-1"}
                """.formatted(email);
        return api.perform(post("/api/team").with(as(admin)).with(csrf()).header(Once.KEY, key)
                .contentType(MediaType.APPLICATION_JSON).content(body));
    }

    @Test
    void anAdminAddsAPersonAndItIsRecorded() throws Exception {
        SignedInUser admin = company("Team");
        String email = "asha-" + UUID.randomUUID() + "@example.com";
        add(admin, email).andExpect(status().isCreated());
        add(admin, email).andExpect(status().isConflict());
        api.perform(get("/api/team").with(as(admin))).andExpect(jsonPath("$.length()").value(2));
        api.perform(get("/api/history").with(as(admin)))
                .andExpect(jsonPath("$.length()").value(1))
                .andExpect(jsonPath("$[0].action").value("added a user"));
    }

    @Test
    void theSameCallSentAgainAddsNobodyTwiceAndGetsTheSameAnswer() throws Exception {
        SignedInUser admin = company("Twice");
        String key = UUID.randomUUID().toString();
        String email = "asha-" + key + "@example.com";
        String first = add(admin, email, key).andExpect(status().isCreated())
                .andReturn().getResponse().getContentAsString();
        String second = add(admin, email, key).andExpect(status().isCreated())
                .andReturn().getResponse().getContentAsString();
        assertThat(second).isEqualTo(first).contains("id");
        api.perform(get("/api/history").with(as(admin))).andExpect(jsonPath("$.length()").value(1));
    }

    @Test
    void aMemberCannotManagePeopleOrReadTheHistory() throws Exception {
        SignedInUser member = user(company("Members").companyId(), Role.MEMBER);
        api.perform(get("/api/team").with(as(member))).andExpect(status().isForbidden());
        api.perform(get("/api/history").with(as(member))).andExpect(status().isForbidden());
        api.perform(get("/api/me").with(as(member))).andExpect(status().isOk());
    }

    private ResultActions reset(SignedInUser admin, UUID user, String temporary) throws Exception {
        return api.perform(post("/api/team/" + user + "/reset-sign-in").with(as(admin)).with(csrf())
                .contentType(MediaType.APPLICATION_JSON)
                .content("{\"temporaryPassword\":\"" + temporary + "\"}"));
    }

    @Test
    void anAdminResetsSomeonesSignInAndTheirSessionEnds() throws Exception {
        SignedInUser admin = company("Reset");
        SignedInUser member = user(admin.companyId(), Role.MEMBER);
        api.perform(get("/api/me").with(as(member))).andExpect(status().isOk());
        reset(admin, member.id(), "short").andExpect(status().isBadRequest());
        reset(admin, member.id(), "temporary-words-2").andExpect(status().isNoContent());

        api.perform(get("/api/me").with(as(member))).andExpect(status().isUnauthorized());
        Account after = scope.call(admin.companyId(), () -> accounts.byId(member.id()).orElseThrow());
        assertThat(after.mustChangePassword()).isTrue();
        assertThat(after.secondFactorConfirmed()).isFalse();
        assertThat(passwords.matches("temporary-words-2", after.passwordHash())).isTrue();
        api.perform(get("/api/history").with(as(admin)))
                .andExpect(jsonPath("$[0].action").value("reset a user's sign-in"));
    }

    @Test
    void nobodyResetsTheirOwnSignInAndAMemberResetsNobody() throws Exception {
        SignedInUser admin = company("Own");
        SignedInUser member = user(admin.companyId(), Role.MEMBER);
        reset(admin, admin.id(), "temporary-words-3").andExpect(status().isBadRequest());
        reset(member, admin.id(), "temporary-words-3").andExpect(status().isForbidden());
    }

    @Test
    void aSwitchedOffPersonIsOutAtOnce() throws Exception {
        SignedInUser admin = company("Off");
        SignedInUser member = user(admin.companyId(), Role.MEMBER);
        api.perform(post("/api/team/" + member.id() + "/deactivate").with(as(admin)).with(csrf()))
                .andExpect(status().isNoContent());
        api.perform(get("/api/me").with(as(member))).andExpect(status().isUnauthorized());
        api.perform(post("/api/team/" + admin.id() + "/deactivate").with(as(admin)).with(csrf()))
                .andExpect(status().isBadRequest());
    }
}
