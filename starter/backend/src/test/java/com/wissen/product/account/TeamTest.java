package com.wissen.product.account;

import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.wissen.product.auth.SignedInUser;
import com.wissen.product.support.ApiTest;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.test.web.servlet.ResultActions;

class TeamTest extends ApiTest {

    private ResultActions add(SignedInUser admin, String email) throws Exception {
        String body = """
                {"email":"%s","name":"Asha","role":"MEMBER","temporaryPassword":"temporary-words-1"}
                """.formatted(email);
        return api.perform(post("/api/team").with(as(admin)).with(csrf())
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
    void aMemberCannotManagePeopleOrReadTheHistory() throws Exception {
        SignedInUser member = user(company("Members").companyId(), Role.MEMBER);
        api.perform(get("/api/team").with(as(member))).andExpect(status().isForbidden());
        api.perform(get("/api/history").with(as(member))).andExpect(status().isForbidden());
        api.perform(get("/api/me").with(as(member))).andExpect(status().isOk());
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
