package com.wissen.product.web;

import java.util.List;
import java.util.Map;

/**
 * One page of a list that may have thousands of entries. The database searches, filters and
 * sorts it: never send a whole list that can grow. `total` counts all entries, `found` those
 * that fit the search and the filters, and `counts` those of each view.
 */
public record PageOf<T>(List<T> rows, long found, long total, int page, int size, Map<String, Long> counts) {

    public static final int MOST = 100;

    /** At least one entry and at most {@link #MOST} on a page. */
    public static int size(int wanted) {
        return Math.clamp(wanted, 1, MOST);
    }

    /** The wanted page, or the last one when it's gone, such as after its last entry was deleted. */
    public static int page(int wanted, int size, long found) {
        long last = Math.max(1, (found + size - 1) / size);
        return (int) Math.clamp((long) wanted, 1, last);
    }

    /** What to look for with LIKE. The signs % and _ that somebody types are only signs. */
    public static String like(String typed) {
        String safe = typed.strip().toLowerCase(java.util.Locale.ROOT)
                .replace("\\", "\\\\").replace("%", "\\%").replace("_", "\\_");
        return "%" + safe + "%";
    }
}
