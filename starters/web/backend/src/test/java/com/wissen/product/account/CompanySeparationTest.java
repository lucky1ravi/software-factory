package com.wissen.product.account;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.wissen.product.auth.SignedInUser;
import com.wissen.product.support.ApiTest;
import java.util.List;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.dao.DataAccessException;

/**
 * One company must never see or change another's data. Every new kind of data needs a
 * test like these.
 */
class CompanySeparationTest extends ApiTest {

    @Autowired
    private RecoveryCodeRepository recoveryCodes;

    @Test
    void anAdminSeesOnlyTheirOwnPeople() throws Exception {
        SignedInUser ours = company("Ours");
        company("Theirs");
        api.perform(get("/api/team").with(as(ours)))
                .andExpect(jsonPath("$.length()").value(1))
                .andExpect(jsonPath("$[0].id").value(ours.id().toString()));
    }

    @Test
    void anotherCompanysUserDoesNotExist() throws Exception {
        SignedInUser ours = company("Ours");
        SignedInUser theirs = company("Theirs");
        api.perform(post("/api/team/" + theirs.id() + "/deactivate").with(as(ours)).with(csrf()))
                .andExpect(status().isNotFound());
        assertThat(scope.call(theirs.companyId(), () -> accounts.byId(theirs.id()).orElseThrow().active()))
                .isTrue();
    }

    @Test
    void anotherCompanysSignInCannotBeReset() throws Exception {
        SignedInUser ours = company("Ours");
        SignedInUser theirs = company("Theirs");
        api.perform(post("/api/team/" + theirs.id() + "/reset-sign-in").with(as(ours)).with(csrf())
                        .contentType(org.springframework.http.MediaType.APPLICATION_JSON)
                        .content("{\"temporaryPassword\":\"temporary-words-4\"}"))
                .andExpect(status().isNotFound());
        api.perform(get("/api/me").with(as(theirs))).andExpect(status().isOk());
    }

    @Test
    void anotherCompanysRecoveryCodesAreInvisible() {
        SignedInUser ours = company("Ours");
        SignedInUser theirs = company("Theirs");
        scope.run(theirs.companyId(),
                () -> recoveryCodes.replace(theirs.companyId(), theirs.id(), List.of("a hash")));
        boolean used = scope.call(ours.companyId(), () -> recoveryCodes.use(theirs.id(), "a hash"));
        assertThat(used).isFalse();
    }

    @Test
    void aQueryWithoutACompanySeesNothing() {
        company("Hidden");
        assertThat(database.sql("SELECT count(*) FROM users").query(Long.class).single()).isZero();
        assertThat(database.sql("SELECT count(*) FROM companies").query(Long.class).single()).isZero();
    }

    @Test
    void aRowCannotBeWrittenIntoAnotherCompany() {
        SignedInUser ours = company("Ours");
        SignedInUser theirs = company("Theirs");
        assertThatThrownBy(() -> scope.run(ours.companyId(), () -> accounts.add(java.util.UUID.randomUUID(),
                theirs.companyId(), "planted@example.com", "Planted", Role.ADMIN, "x")))
                .isInstanceOf(DataAccessException.class);
    }

    @Test
    void historyCannotBeChanged() {
        SignedInUser ours = company("Ours");
        assertThatThrownBy(() -> scope.run(ours.companyId(),
                () -> database.sql("DELETE FROM history").update()))
                .isInstanceOf(DataAccessException.class);
        assertThatThrownBy(() -> scope.run(ours.companyId(),
                () -> database.sql("UPDATE history SET action = 'nothing'").update()))
                .isInstanceOf(DataAccessException.class);
    }
}
