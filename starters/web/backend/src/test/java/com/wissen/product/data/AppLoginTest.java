package com.wissen.product.data;

import static org.assertj.core.api.Assertions.assertThatCode;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.wissen.product.support.ApiTest;
import java.sql.DriverManager;
import java.sql.SQLException;
import org.junit.jupiter.api.Test;

class AppLoginTest extends ApiTest {

    private static void connect(String password) throws SQLException {
        String address = "jdbc:postgresql://localhost:" + databasePort() + "/postgres";
        DriverManager.getConnection(address, "app", password).close();
    }

    @Test
    void theAppsLoginHasThePasswordFromTheSettingsAndNoOther() {
        assertThatCode(() -> connect("only-for-tests")).doesNotThrowAnyException();
        assertThatThrownBy(() -> connect("${appPassword}")).isInstanceOf(SQLException.class);
        assertThatThrownBy(() -> connect("")).isInstanceOf(SQLException.class);
    }
}
