package com.wissen.product.auth;

import static org.assertj.core.api.Assertions.assertThat;
import static org.mockito.ArgumentMatchers.any;
import static org.mockito.Mockito.after;
import static org.mockito.Mockito.timeout;
import static org.mockito.Mockito.verify;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.wissen.product.account.PasswordResetRepository;
import com.wissen.product.support.ApiTest;
import java.nio.charset.StandardCharsets;
import java.security.MessageDigest;
import java.security.NoSuchAlgorithmException;
import java.time.Instant;
import java.util.HexFormat;
import org.junit.jupiter.api.Test;
import org.mockito.ArgumentCaptor;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.http.MediaType;
import org.springframework.mail.SimpleMailMessage;
import org.springframework.mail.javamail.JavaMailSender;
import org.springframework.test.context.TestPropertySource;
import org.springframework.test.context.bean.override.mockito.MockitoBean;
import org.springframework.test.web.servlet.ResultActions;

@TestPropertySource(properties = {
        "product.mail-from=no-reply@example.com",
        "product.public-address=https://app.example.com"})
class PasswordResetTest extends ApiTest {

    private static final String NEW_PASSWORD = "a brand new long password";

    @MockitoBean
    private JavaMailSender mail;
    @Autowired
    private PasswordResetRepository resets;

    private ResultActions send(String path, String body) throws Exception {
        return api.perform(post(path).with(csrf()).contentType(MediaType.APPLICATION_JSON).content(body));
    }

    private ResultActions forgot(String email) throws Exception {
        return send("/api/sign-in/forgot", "{\"email\":\"" + email + "\"}");
    }

    private ResultActions reset(String token, String password) throws Exception {
        return send("/api/sign-in/reset",
                "{\"token\":\"%s\",\"password\":\"%s\"}".formatted(token, password));
    }

    private ResultActions signIn(String email, String password) throws Exception {
        return send("/api/sign-in", "{\"email\":\"%s\",\"password\":\"%s\"}".formatted(email, password));
    }

    private String mailedToken() {
        ArgumentCaptor<SimpleMailMessage> sent = ArgumentCaptor.forClass(SimpleMailMessage.class);
        verify(mail, timeout(5000)).send(sent.capture());
        String text = sent.getValue().getText();
        assertThat(text).contains("https://app.example.com/#reset=");
        return text.split("#reset=")[1].split("\\s")[0];
    }

    @Test
    void theLinkSetsANewPasswordOnceAndEndsOpenSessions() throws Exception {
        SignedInUser admin = company("Forgetful");
        String address = email(admin);
        api.perform(get("/api/sign-in/options")).andExpect(jsonPath("$.passwordReset").value(true));

        forgot(address.toUpperCase()).andExpect(status().isNoContent());
        String token = mailedToken();
        reset(token, "short").andExpect(status().isBadRequest());
        reset(token, NEW_PASSWORD).andExpect(status().isNoContent());
        reset(token, "yet another long password").andExpect(status().isBadRequest());

        signIn(address, PASSWORD).andExpect(status().isUnauthorized());
        // The second factor is still asked for.
        signIn(address, NEW_PASSWORD).andExpect(jsonPath("$.next").value("SET_UP_CODE"));
        api.perform(get("/api/me").with(as(admin))).andExpect(status().isUnauthorized());
    }

    @Test
    void anUnknownAddressGetsTheSameAnswerAndNoMail() throws Exception {
        forgot("nobody@example.com").andExpect(status().isNoContent());
        verify(mail, after(500).never()).send(any(SimpleMailMessage.class));
    }

    @Test
    void askingAgainAtOnceSendsNoSecondMail() throws Exception {
        String address = email(company("Impatient"));
        forgot(address).andExpect(status().isNoContent());
        mailedToken();
        forgot(address).andExpect(status().isNoContent());
        verify(mail, after(500).times(1)).send(any(SimpleMailMessage.class));
    }

    @Test
    void anOldLinkDoesNotWork() throws Exception {
        SignedInUser admin = company("Slow");
        String token = "made-up-for-this-test";
        scope.run(admin.companyId(), () -> resets.add(admin.companyId(), admin.id(), sha256(token),
                Instant.now().minusSeconds(1)));
        reset(token, NEW_PASSWORD).andExpect(status().isBadRequest());
    }

    private static String sha256(String value) {
        try {
            return HexFormat.of().formatHex(MessageDigest.getInstance("SHA-256")
                    .digest(value.getBytes(StandardCharsets.UTF_8)));
        } catch (NoSuchAlgorithmException impossible) {
            throw new IllegalStateException(impossible);
        }
    }
}
