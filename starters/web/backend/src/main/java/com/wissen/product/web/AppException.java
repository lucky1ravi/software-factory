package com.wissen.product.web;

import lombok.Getter;
import org.springframework.http.HttpStatus;

/** A problem that the person who asked can be told about. */
@Getter
public class AppException extends RuntimeException {

    private final HttpStatus status;
    /** The field of the form that it is about, or null. The screen shows it there. */
    private final String field;

    public AppException(HttpStatus status, String message) {
        this(status, message, null);
    }

    public AppException(HttpStatus status, String message, String field) {
        super(message);
        this.status = status;
        this.field = field;
    }
}
