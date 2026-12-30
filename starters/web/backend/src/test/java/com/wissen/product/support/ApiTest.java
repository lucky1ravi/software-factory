package com.wissen.product.support;

import com.wissen.product.account.AccountRepository;
import com.wissen.product.account.Role;
import com.wissen.product.auth.SignedInUser;
import com.wissen.product.data.CompanyScope;
import io.zonky.test.db.postgres.embedded.EmbeddedPostgres;
import java.io.IOException;
import java.nio.file.Files;
import java.nio.file.Path;
import java.sql.Connection;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.List;
import java.util.UUID;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.boot.webmvc.test.autoconfigure.AutoConfigureMockMvc;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.security.authentication.UsernamePasswordAuthenticationToken;
import org.springframework.security.core.authority.SimpleGrantedAuthority;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors;
import org.springframework.test.context.DynamicPropertyRegistry;
import org.springframework.test.context.DynamicPropertySource;
import org.springframework.test.web.servlet.MockMvc;
import org.springframework.test.web.servlet.request.RequestPostProcessor;

/**
 * The whole app against a real PostgreSQL that the tests start themselves. It needs no
 * Docker and no network, but it refuses to run as root.
 */
@SpringBootTest
@AutoConfigureMockMvc
public abstract class ApiTest {

    protected static final String PASSWORD = "a long test password";
    private static final EmbeddedPostgres DATABASE = start();

    @Autowired
    protected MockMvc api;
    @Autowired
    protected CompanyScope scope;
    @Autowired
    protected AccountRepository accounts;
    @Autowired
    protected JdbcClient database;
    @Autowired
    protected PasswordEncoder passwords;

    @DynamicPropertySource
    static void settings(DynamicPropertyRegistry settings) {
        settings.add("spring.datasource.url",
                () -> "jdbc:postgresql://localhost:" + DATABASE.getPort() + "/postgres");
        settings.add("spring.datasource.password", () -> "only-for-tests");
        settings.add("spring.flyway.user", () -> "postgres");
        settings.add("spring.flyway.password", () -> "postgres");
        settings.add("product.secret-key", () -> "dGVzdC1vbmx5LWtleS10aGlydHktdHdvLWJ5dGVzISE=");
    }

    /** A new company with one admin who has a set password. */
    protected SignedInUser company(String name) {
        UUID company = UUID.randomUUID();
        scope.run(company, () -> database.sql("INSERT INTO companies (id, name) VALUES (:id, :name)")
                .param("id", company)
                .param("name", name)
                .update());
        return user(company, Role.ADMIN);
    }

    protected SignedInUser user(UUID company, Role role) {
        UUID id = UUID.randomUUID();
        String email = role.name().toLowerCase() + "-" + id + "@example.com";
        scope.run(company, () -> accounts.add(id, company, email, role.name(), role,
                passwords.encode(PASSWORD)));
        return new SignedInUser(id, company, role, 0);
    }

    protected String email(SignedInUser user) {
        return scope.call(user.companyId(), () -> accounts.byId(user.id()).orElseThrow().email());
    }

    protected static RequestPostProcessor as(SignedInUser user) {
        return SecurityMockMvcRequestPostProcessors.authentication(
                UsernamePasswordAuthenticationToken.authenticated(user, null,
                        List.of(new SimpleGrantedAuthority("ROLE_" + user.role().name()))));
    }

    protected static int databasePort() {
        return DATABASE.getPort();
    }

    /** Only the owner gets in without a password, so that the app's one is really checked. */
    private static EmbeddedPostgres start() {
        try {
            Path data = Files.createTempDirectory("product-db").resolve("data");
            // Only over the network on this computer: a closed test box allows no other way.
            EmbeddedPostgres started = EmbeddedPostgres.builder()
                    .setDataDirectory(data)
                    .setServerConfig("unix_socket_directories", "")
                    .start();
            Files.writeString(data.resolve("pg_hba.conf"), """
                    host all postgres 127.0.0.1/32 trust
                    host all postgres ::1/128 trust
                    host all all 127.0.0.1/32 scram-sha-256
                    host all all ::1/128 scram-sha-256
                    """);
            try (Connection owner = started.getPostgresDatabase().getConnection();
                    Statement reload = owner.createStatement()) {
                reload.execute("SELECT pg_reload_conf()");
            }
            return started;
        } catch (IOException | SQLException problem) {
            throw new IllegalStateException("The test database can't start.", problem);
        }
    }
}
