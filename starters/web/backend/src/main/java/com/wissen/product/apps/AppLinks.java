package com.wissen.product.apps;

import java.util.Map;
import org.springframework.boot.context.properties.ConfigurationProperties;

/**
 * The other apps that may call this one, and the ones that this one calls. Both are
 * empty until they are set, and then nothing can be called this way.
 *
 * <p>A caller named "orders" is set by PRODUCT_APPS_CALLERS_ORDERS_KEY, and a partner
 * that this app calls by PRODUCT_APPS_PARTNERS_ORDERS_URL and ..._KEY.
 */
@ConfigurationProperties("product.apps")
public record AppLinks(Map<String, Caller> callers, Map<String, Partner> partners) {

    /** A key this long can't be guessed. */
    static final int SHORTEST_KEY = 32;

    /**
     * An app that may call this one. It sees the data of one company: that of the person
     * with this email, or of the first admin when none is given.
     */
    public record Caller(String key, String email) {
    }

    public record Partner(String url, String key) {
    }

    public AppLinks {
        callers = callers == null ? Map.of() : Map.copyOf(callers);
        partners = partners == null ? Map.of() : Map.copyOf(partners);
        callers.forEach((name, caller) -> longEnough("callers", name, caller.key()));
        partners.forEach((name, partner) -> {
            longEnough("partners", name, partner.key());
            if (partner.url() == null || partner.url().isBlank()) {
                throw new IllegalStateException("The partner app " + name + " has no address.");
            }
        });
    }

    private static void longEnough(String group, String name, String key) {
        if (key == null || key.length() < SHORTEST_KEY) {
            // The key itself never goes into a message.
            throw new IllegalStateException("The key of product.apps." + group + "." + name
                    + " needs at least " + SHORTEST_KEY + " characters.");
        }
    }
}
