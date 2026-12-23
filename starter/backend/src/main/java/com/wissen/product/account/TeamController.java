package com.wissen.product.account;

import com.wissen.product.auth.SignedInUser;
import jakarta.validation.Valid;
import jakarta.validation.constraints.Email;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.NotNull;
import jakarta.validation.constraints.Size;
import java.util.List;
import java.util.UUID;
import lombok.RequiredArgsConstructor;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;

/** For admins only (see SecurityConfig). The company always comes from who is signed in. */
@RestController
@RequestMapping("/api/team")
@RequiredArgsConstructor
public class TeamController {

    record Member(UUID id, String email, String name, Role role, boolean active) {
    }

    record NewMember(
            @NotBlank @Email @Size(max = 200) String email,
            @NotBlank @Size(max = 200) String name,
            @NotNull Role role,
            @NotNull String temporaryPassword) {
    }

    record Added(UUID id) {
    }

    record Reset(@NotNull String temporaryPassword) {
    }

    private final TeamService team;

    @GetMapping
    List<Member> members(@AuthenticationPrincipal SignedInUser user) {
        return team.members(user.companyId()).stream()
                .map(a -> new Member(a.id(), a.email(), a.name(), a.role(), a.active()))
                .toList();
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    Added add(@AuthenticationPrincipal SignedInUser user, @Valid @RequestBody NewMember member) {
        return new Added(team.add(user.companyId(), user.id(), member.email(), member.name(),
                member.role(), member.temporaryPassword()));
    }

    @PostMapping("/{id}/reset-sign-in")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void resetSignIn(@AuthenticationPrincipal SignedInUser user, @PathVariable UUID id,
            @Valid @RequestBody Reset reset) {
        team.resetSignIn(user.companyId(), user.id(), id, reset.temporaryPassword());
    }

    @PostMapping("/{id}/deactivate")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void deactivate(@AuthenticationPrincipal SignedInUser user, @PathVariable UUID id) {
        team.deactivate(user.companyId(), user.id(), id);
    }
}
