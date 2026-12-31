package com.wissen.product.account;

import com.wissen.product.account.AccountRepository.Line;
import com.wissen.product.account.AccountRepository.Order;
import com.wissen.product.account.AccountRepository.Wanted;
import com.wissen.product.auth.SignedInUser;
import com.wissen.product.data.Once;
import com.wissen.product.web.PageOf;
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
import org.springframework.web.bind.annotation.PutMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestHeader;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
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

    /** `version` is the one that the person saw. See ChangedMeanwhile. */
    record Changed(@NotBlank @Size(max = 200) String name, @NotNull Role role, @NotNull Integer version) {
    }

    record Added(UUID id) {
    }

    record Reset(@NotNull String temporaryPassword) {
    }

    private final TeamService team;
    private final Once once;

    @GetMapping
    List<Member> members(@AuthenticationPrincipal SignedInUser user) {
        return team.members(user.companyId()).stream()
                .map(a -> new Member(a.id(), a.email(), a.name(), a.role(), a.active()))
                .toList();
    }

    /** The same people page by page. The whole list above stays for whoever calls it already. */
    @GetMapping("/page")
    PageOf<Line> page(@AuthenticationPrincipal SignedInUser user,
            @RequestParam(defaultValue = "") String search,
            @RequestParam(defaultValue = "") List<Role> role,
            @RequestParam(defaultValue = "all") String view,
            @RequestParam(defaultValue = "NAME") Order sort,
            @RequestParam(defaultValue = "false") boolean down,
            @RequestParam(defaultValue = "1") int page,
            @RequestParam(defaultValue = "25") int size) {
        Boolean active = "active".equals(view) ? Boolean.TRUE : "off".equals(view) ? Boolean.FALSE : null;
        return team.page(user.companyId(), new Wanted(search, role, active, sort, down), page,
                PageOf.size(size));
    }

    @PutMapping("/{id}")
    Line change(@AuthenticationPrincipal SignedInUser user, @PathVariable UUID id,
            @Valid @RequestBody Changed changed) {
        return team.change(user.companyId(), user.id(), id, changed.name(), changed.role(), changed.version());
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    Added add(@AuthenticationPrincipal SignedInUser user, @Valid @RequestBody NewMember member,
            @RequestHeader(name = Once.KEY, required = false) String key) {
        return once.call(user, key, member, Added.class, () -> new Added(team.add(user.companyId(),
                user.id(), member.email(), member.name(), member.role(), member.temporaryPassword())));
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

    @PostMapping("/{id}/activate")
    @ResponseStatus(HttpStatus.NO_CONTENT)
    void activate(@AuthenticationPrincipal SignedInUser user, @PathVariable UUID id) {
        team.activate(user.companyId(), user.id(), id);
    }
}
