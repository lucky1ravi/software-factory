package com.wissen.product.auth;

import com.wissen.product.account.Role;
import java.io.Serializable;
import java.security.Principal;
import java.util.UUID;

/**
 * Who is signed in. Controllers get it with @AuthenticationPrincipal. The count of
 * resets is the one at sign-in: a later reset ends the session.
 */
public record SignedInUser(UUID id, UUID companyId, Role role, int signInResets)
        implements Principal, Serializable {

    @Override
    public String getName() {
        return id.toString();
    }
}
