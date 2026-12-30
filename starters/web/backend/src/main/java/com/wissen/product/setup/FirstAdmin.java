package com.wissen.product.setup;

import com.wissen.product.account.AccountRepository;
import com.wissen.product.account.PasswordRules;
import com.wissen.product.account.Role;
import com.wissen.product.config.ProductProperties;
import com.wissen.product.data.CompanyScope;
import java.util.Locale;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.core.annotation.Order;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.security.crypto.password.PasswordEncoder;
import org.springframework.stereotype.Component;
import org.springframework.util.StringUtils;

/**
 * Makes the first company and its admin from the settings, once. There is no default
 * password, and the admin has to change the given one at the first sign-in.
 */
@Slf4j
@Component
@Order(2)
@RequiredArgsConstructor
public class FirstAdmin implements ApplicationRunner {

    private final ProductProperties properties;
    private final JdbcClient database;
    private final CompanyScope scope;
    private final AccountRepository accounts;
    private final PasswordEncoder passwords;

    @Override
    public void run(ApplicationArguments arguments) {
        boolean exists = database.sql("SELECT has_any_company()").query(Boolean.class).single();
        if (exists || !StringUtils.hasText(properties.firstAdminEmail())) {
            return;
        }
        PasswordRules.check(properties.firstAdminPassword());
        UUID company = UUID.randomUUID();
        String email = properties.firstAdminEmail().strip().toLowerCase(Locale.ROOT);
        scope.run(company, () -> {
            database.sql("INSERT INTO companies (id, name) VALUES (:id, :name)")
                    .param("id", company)
                    .param("name", properties.firstCompany())
                    .update();
            accounts.add(UUID.randomUUID(), company, email, "Admin", Role.ADMIN,
                    passwords.encode(properties.firstAdminPassword()));
        });
        log.info("Made the first company and its admin.");
    }
}
