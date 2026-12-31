package com.wissen.product.account;

import java.time.Instant;
import java.util.UUID;

/** A user as the database holds it. It holds secrets, so it never leaves the server. */
public record Account(
        UUID id,
        UUID companyId,
        String email,
        String name,
        Role role,
        String passwordHash,
        boolean mustChangePassword,
        String secondFactorSecret,
        boolean secondFactorConfirmed,
        long secondFactorLastStep,
        int failedSignIns,
        Instant lockedUntil,
        boolean active,
        int signInResets) {

    public boolean isLocked(Instant now) {
        return lockedUntil != null && lockedUntil.isAfter(now);
    }
}
