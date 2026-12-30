package com.wissen.product.web;

import java.util.LinkedHashMap;
import java.util.Map;
import org.springframework.http.HttpHeaders;
import org.springframework.http.HttpStatusCode;
import org.springframework.http.ProblemDetail;
import org.springframework.http.ResponseEntity;
import org.springframework.validation.FieldError;
import org.springframework.web.bind.MethodArgumentNotValidException;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.RestControllerAdvice;
import org.springframework.web.context.request.WebRequest;
import org.springframework.web.servlet.mvc.method.annotation.ResponseEntityExceptionHandler;

/**
 * One shape for every error (RFC 9457). Nothing about the inside of the app gets out.
 * "fields" says for each field of a form what is wrong with it, in words for people.
 */
@RestControllerAdvice
public class ApiErrors extends ResponseEntityExceptionHandler {

    private static final String FIELDS = "fields";

    @ExceptionHandler(AppException.class)
    ProblemDetail known(AppException problem) {
        ProblemDetail told = ProblemDetail.forStatusAndDetail(problem.getStatus(), problem.getMessage());
        if (problem.getField() != null) {
            told.setProperty(FIELDS, Map.of(problem.getField(), problem.getMessage()));
        }
        if (problem instanceof ChangedMeanwhile changed) {
            told.setProperty("current", changed.getCurrent());
        }
        return told;
    }

    @Override
    protected ResponseEntity<Object> handleMethodArgumentNotValid(MethodArgumentNotValidException problem,
            HttpHeaders headers, HttpStatusCode status, WebRequest request) {
        Map<String, String> fields = new LinkedHashMap<>();
        for (FieldError wrong : problem.getBindingResult().getFieldErrors()) {
            // A field that is missing is also too short: the first rule that people can act on counts.
            fields.merge(wrong.getField(), words(wrong), (one, other) -> one.equals(MISSING) ? one : other);
        }
        ProblemDetail told = ProblemDetail.forStatusAndDetail(status, "Some entries need another look.");
        told.setProperty(FIELDS, fields);
        return handleExceptionInternal(problem, told, headers, status, request);
    }

    private static final String MISSING = "This is missing.";

    /** The usual rules in plain words. A rule with a message of its own keeps it. */
    private static String words(FieldError wrong) {
        String rule = wrong.getCode() == null ? "" : wrong.getCode();
        return switch (rule) {
            case "NotBlank", "NotNull", "NotEmpty" -> MISSING;
            case "Email" -> "This isn't a whole email address.";
            case "Size" -> "This is too long or too short.";
            default -> wrong.getDefaultMessage() == null ? "This can't be used." : wrong.getDefaultMessage();
        };
    }
}
