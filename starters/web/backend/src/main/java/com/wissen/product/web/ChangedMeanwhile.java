package com.wissen.product.web;

import lombok.Getter;
import org.springframework.http.HttpStatus;

/**
 * Somebody else changed the same thing after this person opened it. The answer carries how it
 * is now, so that they can choose, and nobody's work is overwritten without a word.
 */
@Getter
public class ChangedMeanwhile extends AppException {

    private final transient Object current;

    public ChangedMeanwhile(Object current) {
        super(HttpStatus.CONFLICT, "Somebody else changed this in the meantime. Nothing was saved yet.");
        this.current = current;
    }
}
