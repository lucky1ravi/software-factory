package com.wissen.product.auth;

import com.wissen.product.config.ProductProperties;
import java.nio.ByteBuffer;
import java.nio.charset.StandardCharsets;
import java.security.GeneralSecurityException;
import java.security.SecureRandom;
import java.util.Base64;
import javax.crypto.Cipher;
import javax.crypto.spec.GCMParameterSpec;
import javax.crypto.spec.SecretKeySpec;
import org.springframework.stereotype.Component;

/** Locks small secrets before they go into the database (AES-256-GCM). */
@Component
public class SecretCipher {

    private static final int KEY_BYTES = 32;
    private static final int IV_BYTES = 12;
    private static final int TAG_BITS = 128;

    private final SecretKeySpec key;
    private final SecureRandom random = new SecureRandom();

    public SecretCipher(ProductProperties properties) {
        byte[] bytes = Base64.getDecoder().decode(properties.secretKey());
        if (bytes.length != KEY_BYTES) {
            throw new IllegalStateException("APP_SECRET_KEY must be 32 bytes in Base64.");
        }
        this.key = new SecretKeySpec(bytes, "AES");
    }

    public String lock(String text) {
        byte[] iv = new byte[IV_BYTES];
        random.nextBytes(iv);
        byte[] locked = apply(Cipher.ENCRYPT_MODE, iv, text.getBytes(StandardCharsets.UTF_8));
        byte[] both = ByteBuffer.allocate(IV_BYTES + locked.length).put(iv).put(locked).array();
        return Base64.getEncoder().encodeToString(both);
    }

    public String open(String stored) {
        ByteBuffer both = ByteBuffer.wrap(Base64.getDecoder().decode(stored));
        byte[] iv = new byte[IV_BYTES];
        both.get(iv);
        byte[] locked = new byte[both.remaining()];
        both.get(locked);
        return new String(apply(Cipher.DECRYPT_MODE, iv, locked), StandardCharsets.UTF_8);
    }

    private byte[] apply(int mode, byte[] iv, byte[] input) {
        try {
            Cipher cipher = Cipher.getInstance("AES/GCM/NoPadding");
            cipher.init(mode, key, new GCMParameterSpec(TAG_BITS, iv));
            return cipher.doFinal(input);
        } catch (GeneralSecurityException problem) {
            throw new IllegalStateException("A stored secret can't be locked or opened.", problem);
        }
    }
}
