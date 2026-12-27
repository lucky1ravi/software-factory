package com.wissen.product.apps;

import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.RestController;

@RestController
public class AppCallsController {

    record Ping(String app) {
    }

    /** Says who the key belongs to: the first thing to try when a link doesn't work. */
    @GetMapping("/api/apps/ping")
    Ping ping(@AuthenticationPrincipal CallingApp app) {
        return new Ping(app.name());
    }
}
