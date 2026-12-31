package com.wissen.product.history;

import com.wissen.product.web.PageOf;
import java.sql.Types;
import java.time.Instant;
import java.time.ZoneOffset;
import java.util.List;
import java.util.Map;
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

    /** How the list can be sorted. Only these words reach the database. */
    public enum Order {
        WHEN("h.id", "l.id"), WHO("lower(u.name)", "lower(l.name)");

        private final String column;
        private final String shown;

        Order(String column, String shown) {
            this.column = column;
            this.shown = shown;
        }
    }

    /** `view` is all, changes or sign-ins. `since` is null for everything. */
    public record Wanted(String search, String view, Instant since, Order order, boolean down) {

        /** Nothing but a view was chosen, so its number is known already. */
        boolean onlyView() {
            return search.isBlank() && since == null;
        }
    }

    /** One line of the list, with the photo of who did it. */
    public record Entry(long id, String who, UUID photo, String action, String subject, Instant when) {
    }

    private static final int PAGE = 50;
    private static final String SIGN_IN = """
            h.action IN ('signed in', 'signed in with the company login', 'used a recovery code',
                         'set up a second factor', 'asked for a password link',
                         'set a new password from an email link', 'changed their password',
                         'signed out their other devices')
            """;
    private static final String FITS = " FROM history h JOIN users u ON u.id = h.actor_id "
            + "WHERE (:like = '%%' OR lower(u.name) LIKE :like ESCAPE '\\' OR lower(h.subject) LIKE :like ESCAPE '\\' "
            + "OR h.action LIKE :like ESCAPE '\\') "
            + "AND (CAST(:since AS timestamptz) IS NULL OR h.happened_at >= CAST(:since AS timestamptz)) "
            + "AND (:view = 'all' OR (" + SIGN_IN + ") = (:view = 'sign-ins')) ";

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

    private JdbcClient.StatementSpec ask(String sql, Wanted wanted) {
        return database.sql(sql)
                .param("like", PageOf.like(wanted.search()))
                .param("since", wanted.since() == null ? null : wanted.since().atOffset(ZoneOffset.UTC),
                        Types.TIMESTAMP_WITH_TIMEZONE)
                .param("view", wanted.view());
    }

    public long count(Wanted wanted) {
        return ask("SELECT count(*)" + FITS, wanted).query(Long.class).single();
    }

    /** How many lines there are of each view. */
    public Map<String, Long> counts() {
        return database.sql("SELECT count(*), count(*) FILTER (WHERE " + SIGN_IN + ") FROM history h")
                .query((row, number) -> Map.of("all", row.getLong(1), "sign-ins", row.getLong(2),
                        "changes", row.getLong(1) - row.getLong(2)))
                .single();
    }

    public List<Entry> page(Wanted wanted, int page, int size) {
        String way = wanted.down() ? " DESC" : " ASC";
        // The photos are looked up only for the lines of this page.
        return ask("SELECT l.*, p.id FROM (SELECT h.id, u.name, h.action, h.subject, h.happened_at, "
                + "u.id AS person" + FITS + "ORDER BY " + wanted.order().column + way
                + ", h.id DESC LIMIT :size OFFSET :skip) l LEFT JOIN photos p ON p.user_id = l.person "
                + "ORDER BY " + wanted.order().shown + way + ", l.id DESC", wanted)
                .param("size", size)
                .param("skip", (page - 1L) * size)
                .query((row, number) -> new Entry(row.getLong(1), row.getString(2),
                        row.getObject(7, UUID.class), row.getString(3), row.getString(4),
                        row.getTimestamp(5).toInstant()))
                .list();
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
