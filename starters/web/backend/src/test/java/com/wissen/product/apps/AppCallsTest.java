package com.wissen.product.apps;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.wissen.product.auth.SignedInUser;
import com.wissen.product.support.ApiTest;
import java.util.Map;
import java.util.UUID;
import org.junit.jupiter.api.Test;
import org.springframework.http.HttpHeaders;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.web.servlet.ResultActions;

class AppCallsTest extends ApiTest {

    private static final String KEY = "made-up-key-of-the-orders-app-000001";
    private static final String ANSWERS = "orders-owner-" + UUID.randomUUID() + "@example.com";

    @DynamicPropertySource
    static void link(DynamicPropertyRegistry settings) {
        settings.add("product.apps.callers.orders.key", () -> KEY);
        settings.add("product.apps.callers.orders.email", () -> ANSWERS);
    }

    private ResultActions ping(String key) throws Exception {
        return api.perform(get("/api/apps/ping").header(HttpHeaders.AUTHORIZATION, "Bearer " + key));
    }

    private void theOneWhoAnswersForTheLink() {
        if (accounts.companyOfEmail(ANSWERS).isPresent()) {
            return;
        }
        SignedInUser admin = company("Linked");
        scope.run(admin.companyId(), () -> database.sql("UPDATE users SET email = :email WHERE id = :id")
                .param("email", ANSWERS)
                .param("id", admin.id())
                .update());
    }

    @Test
    void theKeyLetsTheOtherAppIn() throws Exception {
        theOneWhoAnswersForTheLink();
        ping(KEY).andExpect(status().isOk()).andExpect(jsonPath("$.app").value("orders"));
    }

    @Test
    void aWrongKeyOrNoKeyIsRefused() throws Exception {
        theOneWhoAnswersForTheLink();
        ping(KEY + "x").andExpect(status().isUnauthorized());
        api.perform(get("/api/apps/ping")).andExpect(status().isUnauthorized());
    }

    @Test
    void aPersonsSignInDoesNotReachTheAppAddresses() throws Exception {
        api.perform(get("/api/apps/ping").with(as(company("People"))))
                .andExpect(status().isUnauthorized());
    }

    @Test
    void theKeyReachesNothingElse() throws Exception {
        theOneWhoAnswersForTheLink();
        api.perform(get("/api/team").header(HttpHeaders.AUTHORIZATION, "Bearer " + KEY))
                .andExpect(status().isUnauthorized());
    }

    @Test
    void aShortKeyOrAMissingAddressStopsTheStart() {
        assertThatThrownBy(() -> new AppLinks(Map.of("a", new AppLinks.Caller("short", null)), null))
                .hasMessageContaining("at least 32");
        assertThatThrownBy(() -> new AppLinks(null, Map.of("b", new AppLinks.Partner(" ", KEY))))
                .hasMessageContaining("no address")
                .hasMessageNotContaining(KEY);
        assertThat(new AppLinks(null, null).callers()).isEmpty();
    }
}
