package com.wissen.product.account;

import com.wissen.product.web.AppException;
import java.nio.charset.StandardCharsets;
import org.springframework.http.HttpStatus;

/** Long passwords, without rules about which signs they need (NIST SP 800-63B). */
public final class PasswordRules {

    private static final int SHORTEST = 12;
    // BCrypt reads no further than this.
    private static final int MOST_BYTES = 72;

    private PasswordRules() {
    }

    public static void check(String password) {
        check(password, null);
    }

    /** `field` is the name of the form's field, so that the screen shows the message there. */
    public static void check(String password, String field) {
        if (password == null
                || password.codePointCount(0, password.length()) < SHORTEST
                || password.getBytes(StandardCharsets.UTF_8).length > MOST_BYTES) {
            throw new AppException(HttpStatus.BAD_REQUEST,
                    "Use a password of at least 12 characters and at most 72 bytes.", field);
        }
    }
}
