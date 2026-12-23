package com.wissen.product.account;

import java.sql.Timestamp;
import java.time.Instant;
import java.util.Optional;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

/** The links for forgotten passwords. Call it inside a CompanyScope. */
@Repository
@RequiredArgsConstructor
public class PasswordResetRepository {

    private final JdbcClient database;

    /** Works before the company is known. */
    public Optional<UUID> companyOfReset(String tokenHash) {
        return database.sql("SELECT company_of_reset(:hash)")
                .param("hash", tokenHash)
                .query((row, number) -> Optional.ofNullable(row.getObject(1, UUID.class)))
                .single();
    }

    public boolean askedSince(UUID user, Instant since) {
        return database.sql("""
                        SELECT count(*) FROM password_resets
                        WHERE user_id = :user AND created_at > :since
                        """)
                .param("user", user)
                .param("since", Timestamp.from(since))
                .query(Long.class)
                .single() > 0;
    }

    public void add(UUID company, UUID user, String tokenHash, Instant expires) {
        database.sql("""
                        INSERT INTO password_resets (token_hash, user_id, company_id, expires_at)
                        VALUES (:hash, :user, :company, :expires)
                        """)
                .param("hash", tokenHash)
                .param("user", user)
                .param("company", company)
                .param("expires", Timestamp.from(expires))
                .update();
    }

    public void deleteFor(UUID user) {
        database.sql("DELETE FROM password_resets WHERE user_id = :user").param("user", user).update();
    }

    /** Uses a link up. Returns whose it was, or nothing when it is unknown or too old. */
    public Optional<UUID> take(String tokenHash, Instant now) {
        return database.sql("""
                        DELETE FROM password_resets
                        WHERE token_hash = :hash AND expires_at > :now
                        RETURNING user_id
                        """)
                .param("hash", tokenHash)
                .param("now", Timestamp.from(now))
                .query(UUID.class)
                .optional();
    }
}
