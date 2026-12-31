package com.wissen.product.auth;

import static org.assertj.core.api.Assertions.assertThat;

import java.nio.charset.StandardCharsets;
import java.time.Instant;
import org.junit.jupiter.api.Test;

class TotpTest {

    // The secret and the expected codes are the examples in RFC 6238.
    private static final String SECRET =
            Totp.base32("12345678901234567890".getBytes(StandardCharsets.US_ASCII));

    @Test
    void makesTheCodesOfTheStandard() {
        assertThat(Totp.code(SECRET, 59 / 30)).isEqualTo("287082");
        assertThat(Totp.code(SECRET, 1111111109L / 30)).isEqualTo("081804");
    }

    @Test
    void takesACodeOnceAndOnlyNearItsTime() {
        Instant now = Instant.ofEpochSecond(59);
        assertThat(Totp.accept(SECRET, "287082", now, 0)).hasValue(1);
        assertThat(Totp.accept(SECRET, "287082", now, 1)).isEmpty();
        assertThat(Totp.accept(SECRET, "287082", now.plusSeconds(90), 0)).isEmpty();
    }
}
