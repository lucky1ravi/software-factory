package com.wissen.product.data;

import java.sql.Connection;
import java.sql.PreparedStatement;
import java.sql.ResultSet;
import java.sql.SQLException;
import java.sql.Statement;
import org.flywaydb.core.api.callback.Callback;
import org.flywaydb.core.api.callback.Context;
import org.flywaydb.core.api.callback.Event;
import org.springframework.boot.jdbc.autoconfigure.DataSourceProperties;
import org.springframework.stereotype.Component;

/**
 * After the database changes, gives the app's login the password from the settings. It
 * runs at every start, so a new password takes effect with the next one.
 */
@Component
public class AppLogin implements Callback {

    private final DataSourceProperties settings;

    public AppLogin(DataSourceProperties settings) {
        this.settings = settings;
    }

    @Override
    public boolean supports(Event event, Context context) {
        return event == Event.AFTER_MIGRATE;
    }

    @Override
    public boolean canHandleInTransaction(Event event, Context context) {
        return true;
    }

    @Override
    public void handle(Event event, Context context) {
        try {
            Connection owner = context.getConnection();
            try (Statement change = owner.createStatement()) {
                change.execute(command(owner));
            }
        } catch (SQLException problem) {
            throw new IllegalStateException("The app's database login can't be set.", problem);
        }
    }

    @Override
    public String getCallbackName() {
        return "app-login";
    }

    /** The database itself puts the name and the password safely into the command. */
    private String command(Connection owner) throws SQLException {
        try (PreparedStatement build = owner.prepareStatement(
                "SELECT format('ALTER ROLE %I WITH LOGIN PASSWORD %L', ?::text, ?::text)")) {
            build.setString(1, settings.getUsername());
            build.setString(2, settings.getPassword());
            try (ResultSet result = build.executeQuery()) {
                result.next();
                return result.getString(1);
            }
        }
    }
}
