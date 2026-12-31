package com.wissen.product.account;

import com.wissen.product.web.PageOf;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Timestamp;
import java.sql.Types;
import java.time.Instant;
import java.util.List;
import java.util.Optional;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Repository;

/** Reads and writes users. Call it inside a CompanyScope. */
@Repository
@RequiredArgsConstructor
public class AccountRepository {

    private static final String COLUMNS = """
            SELECT id, company_id, email, name, role, password_hash, must_change_password,
                   second_factor_secret, second_factor_confirmed, second_factor_last_step,
                   failed_sign_ins, locked_until, active, sign_in_resets
            FROM users
            """;

    private final JdbcClient database;

    /** The only read that works before the company is known. */
    public Optional<UUID> companyOfEmail(String email) {
        return database.sql("SELECT company_of_email(:email)")
                .param("email", email)
                .query((row, number) -> Optional.ofNullable(row.getObject(1, UUID.class)))
                .single();
    }

    public Optional<Account> byEmail(String email) {
        return database.sql(COLUMNS + "WHERE email = :email")
                .param("email", email)
                .query(this::account)
                .optional();
    }

    public Optional<Account> byId(UUID id) {
        return database.sql(COLUMNS + "WHERE id = :id")
                .param("id", id)
                .query(this::account)
                .optional();
    }

    /** The same, and whoever else wants to hold this account waits until this work is saved. */
    public Optional<Account> hold(UUID id) {
        return database.sql(COLUMNS + "WHERE id = :id FOR UPDATE")
                .param("id", id)
                .query(this::account)
                .optional();
    }

    /** How the list of people can be sorted. Only these words reach the database. */
    public enum Order {
        NAME("lower(name)"), EMAIL("email"), ROLE("role"), ADDED("created_at");

        private final String column;

        Order(String column) {
            this.column = column;
        }
    }

    /** What somebody looks for in the list. Null for `active` means both. */
    public record Wanted(String search, List<Role> roles, Boolean active, Order order, boolean down) {
    }

    /** One line of the list. */
    public record Line(UUID id, String email, String name, Role role, boolean active, int version,
            Instant added, UUID photo) {
    }

    private static final String LINES = """
            SELECT id, email, name, role, active, version, created_at,
                   (SELECT p.id FROM photos p WHERE p.user_id = users.id) AS photo
            FROM users
            """;

    private static final String FITS = """
            WHERE (lower(name) LIKE :like ESCAPE '\\' OR email LIKE :like ESCAPE '\\')
              AND role IN (:roles)
              AND (CAST(:active AS boolean) IS NULL OR active = CAST(:active AS boolean))
            """;

    private JdbcClient.StatementSpec ask(String sql, Wanted wanted) {
        List<Role> roles = wanted.roles().isEmpty() ? List.of(Role.values()) : wanted.roles();
        return database.sql(sql)
                .param("like", PageOf.like(wanted.search()))
                .param("roles", roles.stream().map(Role::name).toList())
                .param("active", wanted.active(), Types.BOOLEAN);
    }

    public long count(Wanted wanted) {
        return ask("SELECT count(*) FROM users " + FITS, wanted).query(Long.class).single();
    }

    /** The id decides between equal entries, so that nobody is on two pages or on none. */
    public List<Line> page(Wanted wanted, int page, int size) {
        String way = wanted.down() ? " DESC" : " ASC";
        return ask(LINES + FITS
                + "ORDER BY " + wanted.order().column + way + ", id LIMIT :size OFFSET :skip", wanted)
                .param("size", size)
                .param("skip", (page - 1L) * size)
                .query(AccountRepository::line)
                .list();
    }

    public Optional<Line> line(UUID id) {
        return database.sql(LINES + "WHERE id = :id")
                .param("id", id)
                .query(AccountRepository::line)
                .optional();
    }

    private static Line line(ResultSet row, int number) throws SQLException {
        return new Line(row.getObject("id", UUID.class), row.getString("email"), row.getString("name"),
                Role.valueOf(row.getString("role")), row.getBoolean("active"), row.getInt("version"),
                row.getTimestamp("created_at").toInstant(), row.getObject("photo", UUID.class));
    }

    /** Changes nothing and gives back false when somebody else was faster. */
    public boolean change(UUID id, String name, Role role, int version) {
        return database.sql("""
                        UPDATE users SET name = :name, role = :role, version = version + 1
                        WHERE id = :id AND version = :version
                        """)
                .param("name", name)
                .param("role", role.name())
                .param("id", id)
                .param("version", version)
                .update() == 1;
    }

    /** Two admins who act on each other at the same moment wait here for one another. */
    public void waitForOtherAdmins() {
        database.sql("SELECT id FROM users WHERE role = 'ADMIN' AND active ORDER BY id FOR UPDATE")
                .query(UUID.class)
                .list();
    }

    public long admins() {
        return database.sql("SELECT count(*) FROM users WHERE role = 'ADMIN' AND active")
                .query(Long.class)
                .single();
    }

    public List<Account> all() {
        return database.sql(COLUMNS + "ORDER BY name, email").query(this::account).list();
    }

    public void add(UUID id, UUID company, String email, String name, Role role, String passwordHash) {
        database.sql("""
                        INSERT INTO users (id, company_id, email, name, role, password_hash)
                        VALUES (:id, :company, :email, :name, :role, :hash)
                        """)
                .param("id", id)
                .param("company", company)
                .param("email", email)
                .param("name", name)
                .param("role", role.name())
                .param("hash", passwordHash)
                .update();
    }

    public void setPassword(UUID id, String passwordHash) {
        database.sql("""
                        UPDATE users SET password_hash = :hash, must_change_password = false
                        WHERE id = :id
                        """)
                .param("hash", passwordHash)
                .param("id", id)
                .update();
    }

    /** A new password that the person chose themselves. Every session ends. */
    public void replacePassword(UUID id, String passwordHash) {
        database.sql("""
                        UPDATE users SET password_hash = :hash, must_change_password = false,
                               sign_in_resets = sign_in_resets + 1
                        WHERE id = :id
                        """)
                .param("hash", passwordHash)
                .param("id", id)
                .update();
    }

    /** Whoever is signed in as this person has to sign in again. */
    public void endSessions(UUID id) {
        database.sql("UPDATE users SET sign_in_resets = sign_in_resets + 1 WHERE id = :id")
                .param("id", id)
                .update();
    }

    public void setSecondFactorSecret(UUID id, String lockedSecret) {
        database.sql("UPDATE users SET second_factor_secret = :secret WHERE id = :id")
                .param("secret", lockedSecret)
                .param("id", id)
                .update();
    }

    public void clearFailures(UUID id) {
        database.sql("UPDATE users SET failed_sign_ins = 0, locked_until = NULL WHERE id = :id")
                .param("id", id)
                .update();
    }

    /** As new: a temporary password, no second factor, and every session over. */
    public void resetSignIn(UUID id, String passwordHash) {
        database.sql("""
                        UPDATE users SET password_hash = :hash, must_change_password = true,
                               second_factor_secret = NULL, second_factor_confirmed = false,
                               second_factor_last_step = 0, failed_sign_ins = 0,
                               locked_until = NULL, sign_in_resets = sign_in_resets + 1
                        WHERE id = :id
                        """)
                .param("hash", passwordHash)
                .param("id", id)
                .update();
    }

    /** Also remembers the code's time step, so that no code works twice. */
    public void acceptSecondFactor(UUID id, long step) {
        database.sql("""
                        UPDATE users SET second_factor_confirmed = true,
                               second_factor_last_step = :step,
                               failed_sign_ins = 0, locked_until = NULL
                        WHERE id = :id
                        """)
                .param("step", step)
                .param("id", id)
                .update();
    }

    public void recordFailure(UUID id, int failures, Instant lockedUntil) {
        database.sql("UPDATE users SET failed_sign_ins = :failures, locked_until = :until WHERE id = :id")
                .param("failures", failures)
                .param("until", lockedUntil == null ? null : Timestamp.from(lockedUntil))
                .param("id", id)
                .update();
    }

    public void setActive(UUID id, boolean active) {
        database.sql("UPDATE users SET active = :active, version = version + 1 WHERE id = :id")
                .param("active", active)
                .param("id", id)
                .update();
    }

    private Account account(ResultSet row, int number) throws SQLException {
        Timestamp locked = row.getTimestamp("locked_until");
        return new Account(
                row.getObject("id", UUID.class),
                row.getObject("company_id", UUID.class),
                row.getString("email"),
                row.getString("name"),
                Role.valueOf(row.getString("role")),
                row.getString("password_hash"),
                row.getBoolean("must_change_password"),
                row.getString("second_factor_secret"),
                row.getBoolean("second_factor_confirmed"),
                row.getLong("second_factor_last_step"),
                row.getInt("failed_sign_ins"),
                locked == null ? null : locked.toInstant(),
                row.getBoolean("active"),
                row.getInt("sign_in_resets"));
    }
}
