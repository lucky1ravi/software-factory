package com.wissen.product.data;

import static org.junit.jupiter.api.Assertions.assertFalse;
import static org.junit.jupiter.api.Assertions.assertNotNull;
import static org.junit.jupiter.api.Assertions.assertTrue;

import io.zonky.test.db.postgres.embedded.EmbeddedPostgres;
import java.io.IOException;
import java.io.InputStream;
import java.nio.charset.StandardCharsets;
import java.sql.Connection;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import java.util.ArrayList;
import java.util.LinkedHashMap;
import java.util.List;
import java.util.Map;
import java.util.regex.Pattern;
import javax.sql.DataSource;
import org.flywaydb.core.Flyway;
import org.flywaydb.core.api.MigrationInfo;
import org.flywaydb.core.api.configuration.FluentConfiguration;
import org.junit.jupiter.api.Test;

/**
 * Every database change is tried against data that is already there, as on a real server.
 * The changes run one at a time. After change n, {@code db/sample/Vn.sql} adds rows that
 * fit the database as it is then. Every later change must work with those rows in place,
 * and keep each row and value. A change that means to alter or remove rows says so in a
 * comment in its file: {@code -- changes data: <table>}.
 */
class UpgradeTest {

    private static final Pattern MEANT = Pattern.compile("(?m)^--\\s*changes data:\\s*(\\w+)");

    /** The rows of one table, each value as text, by the columns that it had. */
    private record Table(List<String> columns, List<List<String>> rows) {}

    @Test
    void everyDatabaseChangeWorksOnDataThatIsThereAndKeepsIt() throws IOException, SQLException {
        try (EmbeddedPostgres server = EmbeddedPostgres.builder()
                .setServerConfig("unix_socket_directories", "")
                .start()) {
            DataSource database = server.getPostgresDatabase();
            MigrationInfo[] changes = flyway(database).load().info().all();
            assertTrue(changes.length > 0, "No database change was found.");
            for (MigrationInfo change : changes) {
                String version = change.getVersion().getVersion();
                try (Connection owner = database.getConnection()) {
                    Map<String, Table> before = tables(owner);
                    flyway(database).target(change.getVersion()).load().migrate();
                    keeps(owner, before, meantFor(change.getScript()), change.getScript());
                    String sample = read("db/sample/V" + version + ".sql");
                    if (sample != null) {
                        try (Statement add = owner.createStatement()) {
                            add.execute(sample);
                        }
                    }
                }
            }
            String last = changes[changes.length - 1].getVersion().getVersion();
            try (Connection owner = database.getConnection()) {
                tables(owner).forEach((name, table) -> assertFalse(table.rows().isEmpty(),
                        "Add sample rows for the table " + name
                                + " to src/test/resources/db/sample/V" + last
                                + ".sql, or to the file of the change that made it."));
            }
        }
    }

    private static FluentConfiguration flyway(DataSource database) {
        return Flyway.configure()
                .dataSource(database)
                .locations("classpath:db/migration")
                .placeholders(Map.of("appUser", "app"));
    }

    private static void keeps(Connection owner, Map<String, Table> before, List<String> meant,
            String change) throws SQLException {
        for (Map.Entry<String, Table> entry : before.entrySet()) {
            String name = entry.getKey();
            Table old = entry.getValue();
            if (meant.contains(name)) {
                continue;
            }
            List<String> columns = columns(owner, name);
            assertTrue(columns.containsAll(old.columns()), change + " removes or renames "
                    + "the table " + name + " or one of its columns " + old.columns());
            List<List<String>> now = rows(owner, name, old.columns());
            for (List<String> row : old.rows()) {
                assertTrue(now.remove(row),
                        change + " loses or alters a row of the table " + name + ".");
            }
        }
    }

    private static Map<String, Table> tables(Connection owner) throws SQLException {
        List<String> names = new ArrayList<>();
        try (Statement ask = owner.createStatement();
                ResultSet found = ask.executeQuery("""
                        SELECT table_name FROM information_schema.tables
                        WHERE table_schema = 'public' AND table_type = 'BASE TABLE'
                          AND table_name <> 'flyway_schema_history'
                        ORDER BY table_name""")) {
            while (found.next()) {
                names.add(found.getString(1));
            }
        }
        Map<String, Table> tables = new LinkedHashMap<>();
        for (String name : names) {
            List<String> columns = columns(owner, name);
            tables.put(name, new Table(columns, rows(owner, name, columns)));
        }
        return tables;
    }

    private static List<String> columns(Connection owner, String table) throws SQLException {
        List<String> columns = new ArrayList<>();
        try (var ask = owner.prepareStatement("""
                SELECT column_name FROM information_schema.columns
                WHERE table_schema = 'public' AND table_name = ?
                ORDER BY ordinal_position""")) {
            ask.setString(1, table);
            try (ResultSet found = ask.executeQuery()) {
                while (found.next()) {
                    columns.add(found.getString(1));
                }
            }
        }
        return columns;
    }

    /** The names come from the database itself, and are quoted. */
    private static List<List<String>> rows(Connection owner, String table, List<String> columns)
            throws SQLException {
        String chosen = String.join(", ", columns.stream().map(UpgradeTest::quoted).toList());
        List<List<String>> rows = new ArrayList<>();
        try (Statement ask = owner.createStatement();
                ResultSet found = ask.executeQuery(
                        "SELECT " + chosen + " FROM " + quoted(table))) {
            while (found.next()) {
                List<String> row = new ArrayList<>();
                for (int column = 1; column <= columns.size(); column++) {
                    row.add(found.getString(column));
                }
                rows.add(row);
            }
        }
        return rows;
    }

    private static String quoted(String name) {
        return '"' + name.replace("\"", "\"\"") + '"';
    }

    private static List<String> meantFor(String script) throws IOException {
        String text = read("db/migration/" + script);
        assertNotNull(text, "The file of " + script + " can't be read.");
        return MEANT.matcher(text).results().map(found -> found.group(1)).toList();
    }

    private static String read(String resource) throws IOException {
        try (InputStream file = UpgradeTest.class.getClassLoader().getResourceAsStream(resource)) {
            return file == null ? null : new String(file.readAllBytes(), StandardCharsets.UTF_8);
        }
    }
}
