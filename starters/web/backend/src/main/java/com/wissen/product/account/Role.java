package com.wissen.product.account;

public enum Role {
    ADMIN("Admin"),
    MEMBER("Member");

    private final String words;

    Role(String words) {
        this.words = words;
    }

    /** The name as people read it. */
    public String words() {
        return words;
    }
}
