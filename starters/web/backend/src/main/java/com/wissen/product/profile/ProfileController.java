package com.wissen.product.profile;

import com.wissen.product.account.AccountRepository;
import com.wissen.product.account.AccountRepository.Line;
import com.wissen.product.account.Role;
import com.wissen.product.auth.SignedInUser;
import com.wissen.product.data.CompanyScope;
import com.wissen.product.history.History;
import com.wissen.product.web.AppException;
import com.wissen.product.web.ChangedMeanwhile;
import jakarta.servlet.http.HttpServletRequest;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import java.io.IOException;
import java.time.Duration;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.http.CacheControl;
import org.springframework.http.HttpStatus;
import org.springframework.http.MediaType;
import org.springframework.http.ResponseEntity;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.DeleteMapping;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RestController;

/** What people see and change about themselves. Their password is in PasswordController. */
@RestController
@RequiredArgsConstructor
public class ProfileController {

    /** `photo` is the id for /api/photos, or null. */
    record Me(String name, String email, Role role, UUID photo, int version) {
        static Me of(Line line) {
            return new Me(line.name(), line.email(), line.role(), line.photo(), line.version());
        }
    }

    record Changed(@NotBlank @Size(max = 200) String name, @NotNull Integer version) {
    }

    private final CompanyScope scope;
    private final AccountRepository accounts;
    private final PhotoRepository photos;
    private final History history;

    @GetMapping("/api/me")
    Me me(@AuthenticationPrincipal SignedInUser user) {
        return scope.call(user.companyId(), () -> Me.of(own(user)));
    }

    @PutMapping("/api/me")
    Me change(@AuthenticationPrincipal SignedInUser user, @Valid @RequestBody Changed changed) {
        return scope.call(user.companyId(), () -> {
            Line before = own(user);
            String name = changed.name().strip();
            if (!accounts.change(user.id(), name, before.role(), changed.version())) {
                throw new ChangedMeanwhile(Me.of(own(user)));
            }
            history.add(user.companyId(), user.id(), "changed their name", before.name() + " → " + name);
            return Me.of(own(user));
        });
    }

    @PutMapping("/api/me/photo")
    Me photo(@AuthenticationPrincipal SignedInUser user, HttpServletRequest request) throws IOException {
        // One byte more than allowed is enough to know, whatever the sender claims.
        byte[] image = PhotoFile.square(request.getInputStream().readNBytes(PhotoFile.MOST_BYTES + 1));
        return scope.call(user.companyId(), () -> {
            photos.replace(user.companyId(), user.id(), image);
            history.add(user.companyId(), user.id(), "changed their photo", own(user).email());
            return Me.of(own(user));
        });
    }

    @DeleteMapping("/api/me/photo")
    Me noPhoto(@AuthenticationPrincipal SignedInUser user) {
        return scope.call(user.companyId(), () -> {
            if (photos.remove(user.id())) {
                history.add(user.companyId(), user.id(), "removed their photo", own(user).email());
            }
            return Me.of(own(user));
        });
    }

    /** A photo never changes under its id, so the person's own browser may keep it for a day. */
    @GetMapping("/api/photos/{id}")
    ResponseEntity<byte[]> photo(@AuthenticationPrincipal SignedInUser user, @PathVariable UUID id) {
        byte[] image = scope.call(user.companyId(), () -> photos.image(id))
                .orElseThrow(() -> new AppException(HttpStatus.NOT_FOUND, "There is no such photo."));
        return ResponseEntity.ok()
                .contentType(MediaType.IMAGE_JPEG)
                .cacheControl(CacheControl.maxAge(Duration.ofDays(1)).cachePrivate())
                .body(image);
    }

    private Line own(SignedInUser user) {
        return accounts.line(user.id())
                .orElseThrow(() -> new AppException(HttpStatus.UNAUTHORIZED, "Sign in again."));
    }
}
