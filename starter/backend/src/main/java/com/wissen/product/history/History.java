package com.wissen.product.history;

import java.time.Instant;
import java.util.List;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

/**
 * Who did what, and when. Lines are only ever added: the database refuses anything
 * else. Record every change of data here, inside the same CompanyScope as the change.
 */
@Repository
@RequiredArgsConstructor
public class History {

    public record Line(long id, String who, String action, String subject, Instant when) {
    }

    private static final int PAGE = 50;

    private final JdbcClient database;

    public void add(UUID company, UUID actor, String action, String subject) {
        database.sql("""
                        INSERT INTO history (company_id, actor_id, action, subject)
                        VALUES (:company, :actor, :action, :subject)
                        """)
                .param("company", company)
                .param("actor", actor)
                .param("action", action)
                .param("subject", subject)
                .update();
    }

    public List<Line> before(long id) {
        return database.sql("""
                        SELECT h.id, u.name, h.action, h.subject, h.happened_at
                        FROM history h JOIN users u ON u.id = h.actor_id
                        WHERE h.id < :before ORDER BY h.id DESC LIMIT :page
                        """)
                .param("before", id)
                .param("page", PAGE)
                .query((row, number) -> new Line(row.getLong(1), row.getString(2), row.getString(3),
                        row.getString(4), row.getTimestamp(5).toInstant()))
                .list();
    }
}
