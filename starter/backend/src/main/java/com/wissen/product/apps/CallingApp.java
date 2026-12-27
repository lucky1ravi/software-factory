package com.wissen.product.apps;

import java.security.Principal;
import java.util.UUID;

/**
 * Another app that is calling. Controllers under /api/apps/ get it with
 * {@code @AuthenticationPrincipal}. It works on one company's data, and changes that it
 * makes are written to History in the name of the person who answers for the link.
 */
public record CallingApp(String name, UUID companyId, UUID actorId) implements Principal {

    @Override
    public String getName() {
        return name;
    }
}
