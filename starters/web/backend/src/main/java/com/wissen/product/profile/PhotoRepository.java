package com.wissen.product.profile;

import java.util.Optional;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

/** The photos of people. Call it inside a CompanyScope. */
@Repository
@RequiredArgsConstructor
class PhotoRepository {

    private final JdbcClient database;

    Optional<byte[]> image(UUID id) {
        return database.sql("SELECT image FROM photos WHERE id = :id")
                .param("id", id)
                .query((row, number) -> row.getBytes(1))
                .optional();
    }

    /** Two uploads at the same moment: the later one stays. */
    void replace(UUID company, UUID user, byte[] image) {
        database.sql("SELECT id FROM users WHERE id = :user FOR UPDATE").param("user", user)
                .query(UUID.class).list();
        remove(user);
        database.sql("INSERT INTO photos (id, user_id, company_id, image) VALUES (:id, :user, :company, :image)")
                .param("id", UUID.randomUUID())
                .param("user", user)
                .param("company", company)
                .param("image", image)
                .update();
    }

    boolean remove(UUID user) {
        return database.sql("DELETE FROM photos WHERE user_id = :user").param("user", user).update() > 0;
    }
}
