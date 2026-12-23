package com.wissen.product.web;

import org.springframework.http.ProblemDetail;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.servlet.mvc.method.annotation.ResponseEntityExceptionHandler;

/** One shape for every error (RFC 9457). Nothing about the inside of the app gets out. */
@RestControllerAdvice
public class ApiErrors extends ResponseEntityExceptionHandler {

    @ExceptionHandler(AppException.class)
    ProblemDetail known(AppException problem) {
        return ProblemDetail.forStatusAndDetail(problem.getStatus(), problem.getMessage());
    }
}
