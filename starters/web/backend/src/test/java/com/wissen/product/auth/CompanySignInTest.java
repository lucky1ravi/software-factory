package com.wissen.product.auth;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.jayway.jsonpath.JsonPath;
import com.nimbusds.jose.JOSEException;
import com.nimbusds.jose.JWSAlgorithm;
import com.nimbusds.jose.JWSHeader;
import com.nimbusds.jose.crypto.RSASSASigner;
import com.nimbusds.jose.jwk.JWKSet;
import com.nimbusds.jose.jwk.RSAKey;
import com.nimbusds.jose.jwk.gen.RSAKeyGenerator;
import com.nimbusds.jwt.JWTClaimsSet;
import com.nimbusds.jwt.SignedJWT;
import com.sun.net.httpserver.HttpServer;
import com.wissen.product.config.CompanyLoginConfig;
import com.wissen.product.config.ProductProperties;
import com.wissen.product.support.ApiTest;
import java.io.IOException;
import java.io.OutputStream;
import java.net.InetSocketAddress;
import java.net.URI;
import java.net.URLDecoder;
import java.nio.charset.StandardCharsets;
import java.time.Instant;
import java.util.Arrays;
import java.util.Date;
import java.util.Map;
import java.util.stream.Collectors;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockHttpSession;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.web.servlet.MvcResult;

/** Sign-in through a company login, against a small stand-in for one. */
class CompanySignInTest extends ApiTest {

    private static final RSAKey KEY = newKey();
    private static final HttpServer LOGIN = startLogin();
    private static final String ISSUER = "http://localhost:" + LOGIN.getAddress().getPort();
    // What the stand-in says about the person at the next sign-in.
    private static volatile Map<String, Object> person = Map.of();

    @DynamicPropertySource
    static void companyLogin(DynamicPropertyRegistry settings) {
        settings.add("product.sso.issuer", () -> ISSUER);
        settings.add("product.sso.client-id", () -> "product");
        settings.add("product.sso.client-secret", () -> "only-for-tests");
        settings.add("product.sso.email-domain", () -> "example.com");
        settings.add("product.public-address", () -> "http://localhost");
        settings.add("server.servlet.session.cookie.same-site", () -> "lax");
    }

    /** Goes to the company login and comes back. Returns the answer to the way back. */
    private MvcResult comeBackAs(String email, boolean checked) throws Exception {
        MvcResult start = api.perform(get("/oauth2/authorization/company"))
                .andExpect(status().is3xxRedirection())
                .andReturn();
        String there = start.getResponse().getRedirectedUrl();
        Map<String, String> asked = Arrays.stream(URI.create(there).getRawQuery().split("&"))
                .map(part -> part.split("=", 2))
                .collect(Collectors.toMap(part -> part[0],
                        part -> URLDecoder.decode(part[1], StandardCharsets.UTF_8)));
        assertThat(asked).containsKeys("code_challenge", "nonce", "state");
        person = Map.of("email", email, "email_verified", checked, "nonce", asked.get("nonce"));
        return api.perform(get("/login/oauth2/code/company")
                        .session((MockHttpSession) start.getRequest().getSession(false))
                        .param("code", "one-code")
                        .param("state", asked.get("state")))
                .andReturn();
    }

    private static MockHttpSession session(MvcResult result) {
        MockHttpSession session = (MockHttpSession) result.getRequest().getSession(false);
        return session == null ? new MockHttpSession() : session;
    }

    @Test
    void aKnownPersonStillGivesTheSecondFactor() throws Exception {
        SignedInUser admin = company("Single");
        MvcResult back = comeBackAs(email(admin), true);
        assertThat(back.getResponse().getRedirectedUrl()).isEqualTo("/");
        MockHttpSession session = session(back);

        api.perform(get("/api/me").session(session)).andExpect(status().isUnauthorized());
        api.perform(get("/api/sign-in/options").session(session))
                .andExpect(jsonPath("$.companySignIn").value(true))
                .andExpect(jsonPath("$.next").value("SET_UP_CODE"));
        String setup = api.perform(get("/api/sign-in/code-setup").session(session))
                .andReturn().getResponse().getContentAsString();
        String code = Totp.code(JsonPath.read(setup, "$.secret"), Instant.now().getEpochSecond() / 30);
        api.perform(post("/api/sign-in/code").session(session).with(csrf())
                        .contentType(MediaType.APPLICATION_JSON).content("{\"code\":\"" + code + "\"}"))
                .andExpect(status().isOk());
        api.perform(get("/api/me").session(session)).andExpect(jsonPath("$.role").value("ADMIN"));
    }

    @Test
    void nobodyElseGetsIn() throws Exception {
        String known = email(company("Strict"));
        for (MvcResult back : new MvcResult[] {
                comeBackAs("stranger@example.com", true),
                comeBackAs(known, false),
                comeBackAs("someone@other.example", true)}) {
            assertThat(back.getResponse().getRedirectedUrl()).isEqualTo(CompanySignIn.FAILED);
            MockHttpSession session = session(back);
            api.perform(get("/api/me").session(session)).andExpect(status().isUnauthorized());
            api.perform(get("/api/sign-in/options").session(session))
                    .andExpect(jsonPath("$.next").doesNotExist());
        }
    }

    @Test
    void halfSetSettingsStopTheStart() {
        ProductProperties settings = new ProductProperties("key", "", "", "", "https://app.example.com",
                "", new ProductProperties.Sso(ISSUER, "product", "secret", "example.com", false, false));
        assertThatThrownBy(() -> new CompanyLoginConfig().companyLogin(settings, "strict"))
                .isInstanceOf(IllegalStateException.class)
                .hasMessageContaining("COOKIE_SAME_SITE");
    }

    private static RSAKey newKey() {
        try {
            return new RSAKeyGenerator(2048).keyID("test").generate();
        } catch (JOSEException problem) {
            throw new IllegalStateException(problem);
        }
    }

    private static String idToken() {
        Instant now = Instant.now();
        JWTClaimsSet.Builder claims = new JWTClaimsSet.Builder()
                .issuer(ISSUER)
                .audience("product")
                .subject("person-1")
                .issueTime(Date.from(now))
                .expirationTime(Date.from(now.plusSeconds(300)));
        person.forEach(claims::claim);
        SignedJWT token = new SignedJWT(
                new JWSHeader.Builder(JWSAlgorithm.RS256).keyID(KEY.getKeyID()).build(), claims.build());
        try {
            token.sign(new RSASSASigner(KEY));
        } catch (JOSEException problem) {
            throw new IllegalStateException(problem);
        }
        return token.serialize();
    }

    private static HttpServer startLogin() {
        try {
            HttpServer server = HttpServer.create(new InetSocketAddress("localhost", 0), 0);
            String base = "http://localhost:" + server.getAddress().getPort();
            server.createContext("/.well-known/openid-configuration", exchange -> answer(exchange, """
                    {"issuer":"%1$s","authorization_endpoint":"%1$s/authorize",
                     "token_endpoint":"%1$s/token","jwks_uri":"%1$s/keys",
                     "response_types_supported":["code"],"subject_types_supported":["public"],
                     "id_token_signing_alg_values_supported":["RS256"]}
                    """.formatted(base)));
            server.createContext("/keys",
                    exchange -> answer(exchange, new JWKSet(KEY.toPublicJWK()).toString()));
            server.createContext("/token", exchange -> answer(exchange, """
                    {"access_token":"a","token_type":"Bearer","expires_in":300,"id_token":"%s"}
                    """.formatted(idToken())));
            server.start();
            return server;
        } catch (IOException problem) {
            throw new IllegalStateException(problem);
        }
    }

    private static void answer(com.sun.net.httpserver.HttpExchange exchange, String json)
            throws IOException {
        byte[] body = json.getBytes(StandardCharsets.UTF_8);
        exchange.getResponseHeaders().add("Content-Type", "application/json");
        exchange.sendResponseHeaders(200, body.length);
        try (OutputStream out = exchange.getResponseBody()) {
            out.write(body);
        }
    }
}
