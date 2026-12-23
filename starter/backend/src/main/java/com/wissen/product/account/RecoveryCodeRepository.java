package com.wissen.product.account;

import java.util.List;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

/** The hashes of people's recovery codes. Call it inside a CompanyScope. */
@Repository
@RequiredArgsConstructor
public class RecoveryCodeRepository {

    private final JdbcClient database;

    public void replace(UUID company, UUID user, List<String> hashes) {
        removeAll(user);
        for (String hash : hashes) {
            database.sql("""
                            INSERT INTO recovery_codes (user_id, company_id, code_hash)
                            VALUES (:user, :company, :hash)
                            """)
                    .param("user", user)
                    .param("company", company)
                    .param("hash", hash)
                    .update();
        }
    }

    /** True when the code was there. It is gone afterwards, so that no code works twice. */
    public boolean use(UUID user, String hash) {
        return database.sql("DELETE FROM recovery_codes WHERE user_id = :user AND code_hash = :hash")
                .param("user", user)
                .param("hash", hash)
                .update() == 1;
    }

    public void removeAll(UUID user) {
        database.sql("DELETE FROM recovery_codes WHERE user_id = :user").param("user", user).update();
    }
}
