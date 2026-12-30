package com.wissen.product.auth;

import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Size;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

@RestController
@RequestMapping("/api/sign-in")
@RequiredArgsConstructor
public class PasswordResetController {

    record Forgot(@NotBlank @Size(max = 200) String email) {
    }

    record Reset(@NotBlank @Size(max = 100) String token, @NotBlank @Size(max = 200) String password) {
    }

    private final PasswordReset reset;

    @PostMapping("/forgot")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void forgot(@Valid @RequestBody Forgot body) {
        reset.ask(body.email());
    }

    @PostMapping("/reset")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void reset(@Valid @RequestBody Reset body) {
        reset.use(body.token(), body.password());
    }
}
