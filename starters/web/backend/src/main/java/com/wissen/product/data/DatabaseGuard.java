package com.wissen.product.data;

import lombok.RequiredArgsConstructor;
import org.springframework.boot.ApplicationArguments;
import org.springframework.boot.ApplicationRunner;
import org.springframework.core.annotation.Order;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;

/**
 * Stops the app when its database login could see every company's rows, for example
 * because someone gave it the owner's login.
 */
@Component
@Order(1)
@RequiredArgsConstructor
public class DatabaseGuard implements ApplicationRunner {

    private final JdbcClient database;

    @Override
    public void run(ApplicationArguments arguments) {
        boolean tooStrong = database.sql("""
                        SELECT rolsuper OR rolbypassrls OR EXISTS (
                                 SELECT 1 FROM pg_tables
                                 WHERE tablename = 'users' AND tableowner = current_user)
                        FROM pg_roles WHERE rolname = current_user
                        """)
                .query(Boolean.class)
                .single();
        if (tooStrong) {
            throw new IllegalStateException(
                    "DB_APP_USER must not be a superuser or own the tables. "
                            + "Companies would not be kept apart.");
        }
    }
}
