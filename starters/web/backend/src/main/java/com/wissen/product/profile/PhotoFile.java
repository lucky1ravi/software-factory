package com.wissen.product.profile;

import com.wissen.product.web.AppException;
import java.awt.Color;
import java.awt.Graphics2D;
import java.awt.Rectangle;
import java.awt.RenderingHints;
import java.awt.image.BufferedImage;
import java.io.ByteArrayInputStream;
import java.io.ByteArrayOutputStream;
import java.io.IOException;
import java.util.Iterator;
import java.util.Locale;
import java.util.Set;
import javax.imageio.ImageIO;
import javax.imageio.ImageReadParam;
import javax.imageio.ImageReader;
import javax.imageio.stream.ImageInputStream;
import javax.imageio.stream.MemoryCacheImageInputStream;
import org.springframework.http.HttpStatus;

/**
 * Draws an uploaded photo again, as a small square. So nothing else that was in the file is
 * kept, such as the place where it was taken, and no file comes back as it was sent.
 */
final class PhotoFile {

    static final int MOST_BYTES = 5 * 1024 * 1024;

    private static final int SIDE = 256;
    // A small file can claim to be a huge picture, and would fill the memory.
    private static final long MOST_POINTS = 60_000_000;
    private static final Set<String> KINDS = Set.of("jpeg", "png");

    private PhotoFile() {
    }

    static byte[] square(byte[] file) {
        if (file.length > MOST_BYTES) {
            throw refused("This photo is larger than 5 MB. Choose a smaller one.");
        }
        try (ImageInputStream input = new MemoryCacheImageInputStream(new ByteArrayInputStream(file))) {
            Iterator<ImageReader> readers = ImageIO.getImageReaders(input);
            if (!readers.hasNext()) {
                throw noPhoto();
            }
            ImageReader reader = readers.next();
            try {
                if (!KINDS.contains(reader.getFormatName().toLowerCase(Locale.ROOT))) {
                    throw noPhoto();
                }
                reader.setInput(input, true, true);
                return drawn(middle(reader));
            } finally {
                reader.dispose();
            }
            // Broken files end in many kinds of faults, also in ones that aren't an IOException.
        } catch (IOException | IllegalArgumentException | IndexOutOfBoundsException | NegativeArraySizeException broken) {
            throw noPhoto();
        }
    }

    /** The square in the middle, read with fewer points when there are many more than needed. */
    private static BufferedImage middle(ImageReader reader) throws IOException {
        int width = reader.getWidth(0);
        int height = reader.getHeight(0);
        if ((long) width * height > MOST_POINTS) {
            throw refused("This photo has too many points. Choose a smaller one.");
        }
        int side = Math.min(width, height);
        int step = Math.max(1, side / (2 * SIDE));
        ImageReadParam how = reader.getDefaultReadParam();
        how.setSourceRegion(new Rectangle((width - side) / 2, (height - side) / 2, side, side));
        how.setSourceSubsampling(step, step, 0, 0);
        return reader.read(0, how);
    }

    private static byte[] drawn(BufferedImage photo) throws IOException {
        BufferedImage small = new BufferedImage(SIDE, SIDE, BufferedImage.TYPE_INT_RGB);
        Graphics2D pen = small.createGraphics();
        pen.setRenderingHint(RenderingHints.KEY_INTERPOLATION, RenderingHints.VALUE_INTERPOLATION_BICUBIC);
        pen.drawImage(photo, 0, 0, SIDE, SIDE, Color.WHITE, null);
        pen.dispose();
        ByteArrayOutputStream file = new ByteArrayOutputStream();
        ImageIO.write(small, "jpg", file);
        return file.toByteArray();
    }

    private static AppException noPhoto() {
        return refused("This file isn't a photo that works here. Choose a JPG or PNG.");
    }

    private static AppException refused(String why) {
        return new AppException(HttpStatus.BAD_REQUEST, why);
    }
}
