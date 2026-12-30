package com.wissen.product.profile;

import static org.assertj.core.api.Assertions.assertThat;
import static org.springframework.security.test.web.servlet.request.SecurityMockMvcRequestPostProcessors.csrf;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.delete;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.get;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.post;
import static org.springframework.test.web.servlet.request.MockMvcRequestBuilders.put;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.jsonPath;
import static org.springframework.test.web.servlet.result.MockMvcResultMatchers.status;

import com.jayway.jsonpath.JsonPath;
import com.wissen.product.account.Role;
import com.wissen.product.auth.SignedInUser;
import com.wissen.product.support.ApiTest;
import java.awt.image.BufferedImage;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.nio.charset.StandardCharsets;
import javax.imageio.ImageIO;
import org.junit.jupiter.api.Test;
import org.springframework.http.MediaType;
import org.springframework.mock.web.MockHttpSession;
import org.springframework.test.web.servlet.ResultActions;

/** A person's own name, photo, password, history and notifications. */
class ProfileTest extends ApiTest {

    private static byte[] picture(int width, int height, String kind) throws IOException {
        ByteArrayOutputStream file = new ByteArrayOutputStream();
        ImageIO.write(new BufferedImage(width, height, BufferedImage.TYPE_INT_RGB), kind, file);
        return file.toByteArray();
    }

    private ResultActions upload(SignedInUser user, byte[] file) throws Exception {
        return api.perform(put("/api/me/photo").with(as(user)).with(csrf())
                .contentType(MediaType.IMAGE_JPEG).content(file));
    }

    private ResultActions send(SignedInUser user, String path, String body) throws Exception {
        return api.perform(put(path).with(as(user)).with(csrf())
                .contentType(MediaType.APPLICATION_JSON).content(body));
    }

    @Test
    void aPhotoIsDrawnAgainAsASmallSquareAndOnlyTheCompanySeesIt() throws Exception {
        SignedInUser me = company("Photos");
        SignedInUser member = user(me.companyId(), Role.MEMBER);
        String answer = upload(me, picture(1200, 700, "png")).andExpect(status().isOk())
                .andReturn().getResponse().getContentAsString();
        String address = "/api/photos/" + JsonPath.read(answer, "$.photo");
        byte[] kept = api.perform(get(address).with(as(member))).andExpect(status().isOk())
                .andReturn().getResponse().getContentAsByteArray();
        BufferedImage image = ImageIO.read(new ByteArrayInputStream(kept));
        assertThat(image.getWidth()).isEqualTo(256);
        assertThat(image.getHeight()).isEqualTo(256);
        api.perform(get(address).with(as(company("Others")))).andExpect(status().isNotFound());
        api.perform(get(address)).andExpect(status().isUnauthorized());

        String next = upload(me, picture(20, 10, "jpg")).andExpect(status().isOk())
                .andReturn().getResponse().getContentAsString();
        assertThat(next).isNotEqualTo(answer);
        api.perform(get(address).with(as(me))).andExpect(status().isNotFound());
        api.perform(delete("/api/me/photo").with(as(me)).with(csrf())).andExpect(status().isOk())
                .andExpect(jsonPath("$.photo").doesNotExist());
    }

    @Test
    void whatIsNoPhotoIsRefusedInPlainWords() throws Exception {
        SignedInUser me = company("Files");
        byte[] cut = java.util.Arrays.copyOf(picture(300, 300, "png"), 60);
        for (byte[] file : new byte[][] {
            "<svg onload='x()'/>".getBytes(StandardCharsets.UTF_8), new byte[0], cut, picture(9, 9, "gif")}) {
            upload(me, file).andExpect(status().isBadRequest())
                    .andExpect(jsonPath("$.detail").value(
                            "This file isn't a photo that works here. Choose a JPG or PNG."));
        }
        upload(me, new byte[PhotoFile.MOST_BYTES + 50]).andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.detail").value("This photo is larger than 5 MB. Choose a smaller one."));
        // A small file that claims to be 30,000 by 30,000 points.
        byte[] bomb = picture(9, 9, "png");
        bomb[18] = bomb[22] = 0x75;
        bomb[19] = bomb[23] = 0x30;
        upload(me, bomb).andExpect(status().isBadRequest());
    }

    @Test
    void theOwnNameChangesAndNothingElse() throws Exception {
        SignedInUser me = user(company("Names").companyId(), Role.MEMBER);
        send(me, "/api/me", "{\"name\":\" Asha Rao \",\"role\":\"ADMIN\",\"version\":0}")
                .andExpect(status().isOk())
                .andExpect(jsonPath("$.name").value("Asha Rao"))
                .andExpect(jsonPath("$.role").value("MEMBER"));
        send(me, "/api/me", "{\"name\":\"Late\",\"version\":0}").andExpect(status().isConflict())
                .andExpect(jsonPath("$.current.name").value("Asha Rao"));
        send(me, "/api/me", "{\"name\":\"  \",\"version\":1}").andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.fields.name").value("This is missing."));
    }

    @Test
    void aNewPasswordEndsEveryOtherSession() throws Exception {
        SignedInUser me = company("Password");
        String body = "{\"current\":\"%s\",\"password\":\"%s\"}";
        send(me, "/api/me/password", body.formatted("not my password", "another long password"))
                .andExpect(status().isBadRequest())
                .andExpect(jsonPath("$.fields.current").value("This isn't your password."));
        send(me, "/api/me/password", body.formatted(PASSWORD, "short"))
                .andExpect(jsonPath("$.fields.password").exists());
        send(me, "/api/me/password", body.formatted(PASSWORD, PASSWORD))
                .andExpect(jsonPath("$.fields.password").value("Choose a different password."));

        MockHttpSession here = (MockHttpSession) send(me, "/api/me/password",
                body.formatted(PASSWORD, "another long password")).andExpect(status().isNoContent())
                .andReturn().getRequest().getSession();
        api.perform(get("/api/me").session(here)).andExpect(status().isOk());
        api.perform(get("/api/me").with(as(me))).andExpect(status().isUnauthorized());
    }

    @Test
    void wrongPasswordsLockLikeAtTheSignIn() throws Exception {
        SignedInUser me = company("Guessing");
        String wrong = "{\"current\":\"a guess\",\"password\":\"another long password\"}";
        for (int n = 0; n < 5; n++) {
            send(me, "/api/me/password", wrong).andExpect(status().isBadRequest());
        }
        send(me, "/api/me/password", wrong.replace("a guess", PASSWORD)).andExpect(status().isConflict());
    }

    @Test
    void otherDevicesAreSignedOutAndThisOneIsNot() throws Exception {
        SignedInUser me = company("Devices");
        MockHttpSession here = (MockHttpSession) api.perform(post("/api/me/sign-out-elsewhere")
                        .with(as(me)).with(csrf())).andExpect(status().isNoContent())
                .andReturn().getRequest().getSession();
        api.perform(get("/api/me").session(here)).andExpect(status().isOk());
        api.perform(get("/api/me").with(as(me))).andExpect(status().isUnauthorized());
    }
}
