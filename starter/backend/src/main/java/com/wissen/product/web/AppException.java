package com.wissen.product.web;

import lombok.Getter;
import org.springframework.http.HttpStatus;

/** A problem that the person who asked can be told about. */
@Getter
public class AppException extends RuntimeException {

    private final HttpStatus status;

    public AppException(HttpStatus status, String message) {
        super(message);
        this.status = status;
    }
}
