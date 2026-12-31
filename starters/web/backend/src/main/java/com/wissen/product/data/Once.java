package com.wissen.product.data;

import com.wissen.product.auth.SignedInUser;
import com.wissen.product.config.ProductProperties;
import com.wissen.product.web.AppException;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.util.Base64;
import java.util.HexFormat;
import java.util.function.Supplier;
import javax.crypto.Mac;
import javax.crypto.spec.SecretKeySpec;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;
import tools.jackson.databind.json.JsonMapper;

/**
 * Does something once, also when the same call arrives twice: after a double click, or
 * because the first answer got lost on the way. The second call gets the first one's answer.
 *
 * <p>The work and the note that it was done are saved together or not at all. Two calls at
 * the same moment wait for each other in the database. Only what is in the database can be
 * undone with it: send an email or take money after this, with a key of its own.
 */
@Component
@RequiredArgsConstructor
public class Once {

    /** The header with the key. The screens send it by themselves with every POST. */
    public static final String KEY = "Idempotency-Key";

    private final CompanyScope scope;
    private final JdbcClient database;
    private final JsonMapper json;
    private final ProductProperties settings;

    private record Done(String sent, String answer) {
    }

    /**
     * Without a key the work is simply done, for callers that don't know of it. `sent` is
     * what the caller asked for: the same key with something else is refused.
     */
    public <T> T call(SignedInUser user, String key, Object sent, Class<T> answer, Supplier<T> work) {
        if (key == null) {
            return scope.call(user.companyId(), work);
        }
        if (!key.matches("[\\w-]{8,100}")) {
            throw new AppException(HttpStatus.BAD_REQUEST, "The " + KEY + " can't be used.");
        }
        String print = fingerprint(sent);
        return scope.call(user.companyId(), () -> {
            if (!isFirst(user, key, print)) {
                return earlier(user, key, print, answer);
            }
            T given = work.get();
            database.sql("UPDATE done_calls SET answer = :answer WHERE user_id = :user AND call_key = :key")
                    .param("answer", json.writeValueAsString(given))
                    .param("user", user.id())
                    .param("key", key)
                    .update();
            return given;
        });
    }

    /** Waits when the same call is being done right now, until that one is through. */
    private boolean isFirst(SignedInUser user, String key, String print) {
        database.sql("DELETE FROM done_calls WHERE company_id = :company AND done_at < now() - interval '1 day'")
                .param("company", user.companyId())
                .update();
        return database.sql("""
                        INSERT INTO done_calls (company_id, user_id, call_key, sent)
                        VALUES (:company, :user, :key, :sent) ON CONFLICT DO NOTHING""")
                .param("company", user.companyId())
                .param("user", user.id())
                .param("key", key)
                .param("sent", print)
                .update() == 1;
    }

    private <T> T earlier(SignedInUser user, String key, String print, Class<T> answer) {
        Done done = database.sql("SELECT sent, answer FROM done_calls WHERE user_id = :user AND call_key = :key")
                .param("user", user.id())
                .param("key", key)
                .query(Done.class)
                .single();
        if (!done.sent().equals(print)) {
            throw new AppException(HttpStatus.CONFLICT, "This was already sent with other content. Try again.");
        }
        return json.readValue(done.answer(), answer);
    }

    /** With the app's secret, so that nobody can guess a password from it. */
    private String fingerprint(Object sent) {
        try {
            Mac mac = Mac.getInstance("HmacSHA256");
            mac.init(new SecretKeySpec(Base64.getDecoder().decode(settings.secretKey()), "HmacSHA256"));
            String all = "once " + sent.getClass().getName() + " " + json.writeValueAsString(sent);
            return HexFormat.of().formatHex(mac.doFinal(all.getBytes(StandardCharsets.UTF_8)));
        } catch (GeneralSecurityException problem) {
            throw new IllegalStateException("A fingerprint can't be made.", problem);
        }
    }
}
