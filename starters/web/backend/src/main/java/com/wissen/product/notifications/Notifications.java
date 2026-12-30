package com.wissen.product.notifications;

import com.wissen.product.web.PageOf;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.time.Instant;
import java.util.List;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

/**
 * What people are told inside the app. Tell them inside the same CompanyScope as the change
 * that it's about, so that nobody hears of something that didn't happen. A title says who did
 * what, such as "Asha Rao shared a list with you".
 */
@Repository
@RequiredArgsConstructor
public class Notifications {

    /** `link` is an address inside the app, or empty. `kind` chooses the picture. */
    public record News(String kind, String title, String body, String link) {
    }

    public record Line(long id, String kind, String title, String body, String link, Instant when,
            boolean seen) {
    }

    private static final String LINES = """
            SELECT id, kind, title, body, link, created_at, seen_at IS NOT NULL AS seen
            FROM notifications WHERE user_id = :user
            """;
    private static final String FITS = """
             AND (lower(title) LIKE :like ESCAPE '\\' OR lower(body) LIKE :like ESCAPE '\\')
             AND (:view = 'all' OR (seen_at IS NULL) = (:view = 'new'))
            """;

    private final JdbcClient database;

    public void tell(UUID company, UUID user, News news) {
        database.sql("""
                        INSERT INTO notifications (company_id, user_id, kind, title, body, link)
                        VALUES (:company, :user, :kind, :title, :body, :link)
                        """)
                .param("company", company)
                .param("user", user)
                .param("kind", news.kind())
                .param("title", news.title())
                .param("body", news.body())
                .param("link", news.link())
                .update();
    }

    /** All active admins but the one who did it, and but the one it's about. */
    public void tellOtherAdmins(UUID company, UUID actor, UUID about, News news) {
        database.sql("""
                        INSERT INTO notifications (company_id, user_id, kind, title, body, link)
                        SELECT :company, id, :kind, :title, :body, :link FROM users
                        WHERE role = 'ADMIN' AND active AND id NOT IN (:actor, :about)
                        """)
                .param("company", company)
                .param("actor", actor)
                .param("about", about)
                .param("kind", news.kind())
                .param("title", news.title())
                .param("body", news.body())
                .param("link", news.link())
                .update();
    }

    public long fresh(UUID user) {
        return database.sql("SELECT count(*) FROM notifications WHERE user_id = :user AND seen_at IS NULL")
                .param("user", user)
                .query(Long.class)
                .single();
    }

    /** The newest ones, either those that are new to the person or those that they have seen. */
    public List<Line> newest(UUID user, boolean seen, int most) {
        return database.sql(LINES + " AND (seen_at IS NOT NULL) = :seen ORDER BY id DESC LIMIT :most")
                .param("user", user)
                .param("seen", seen)
                .param("most", most)
                .query(Notifications::line)
                .list();
    }

    public long all(UUID user) {
        return count(user, "", "all");
    }

    public long count(UUID user, String search, String view) {
        return database.sql("SELECT count(*) FROM notifications WHERE user_id = :user " + FITS)
                .param("user", user)
                .param("like", PageOf.like(search))
                .param("view", view)
                .query(Long.class)
                .single();
    }

    /** The new ones come first, whatever their age. */
    public List<Line> page(UUID user, String search, String view, int page, int size) {
        return database.sql(LINES + FITS
                        + " ORDER BY (seen_at IS NULL) DESC, id DESC LIMIT :size OFFSET :skip")
                .param("user", user)
                .param("like", PageOf.like(search))
                .param("view", view)
                .param("size", size)
                .param("skip", (page - 1L) * size)
                .query(Notifications::line)
                .list();
    }

    /** `upTo` is the newest one on the person's screen: what came after it stays new. */
    public void seen(UUID user, long from, long upTo) {
        database.sql("""
                        UPDATE notifications SET seen_at = now()
                        WHERE user_id = :user AND seen_at IS NULL AND id BETWEEN :from AND :to
                        """)
                .param("user", user)
                .param("from", from)
                .param("to", upTo)
                .update();
    }

    private static Line line(ResultSet row, int number) throws SQLException {
        return new Line(row.getLong("id"), row.getString("kind"), row.getString("title"),
                row.getString("body"), row.getString("link"),
                row.getTimestamp("created_at").toInstant(), row.getBoolean("seen"));
    }
}
