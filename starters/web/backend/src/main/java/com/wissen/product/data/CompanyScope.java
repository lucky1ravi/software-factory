package com.wissen.product.data;

import java.util.UUID;
import java.util.function.Supplier;
import lombok.RequiredArgsConstructor;
import org.springframework.jdbc.core.simple.JdbcClient;
import org.springframework.stereotype.Component;
import org.springframework.transaction.support.TransactionTemplate;

/**
 * Runs database work for one company. All work on company data goes through here:
 * without it, the database shows no rows at all.
 */
@Component
@RequiredArgsConstructor
public class CompanyScope {

    private final TransactionTemplate transaction;
    private final JdbcClient database;

    public <T> T call(UUID company, Supplier<T> work) {
        return transaction.execute(status -> {
            database.sql("SELECT set_config('app.company_id', :company, true)")
                    .param("company", company.toString())
                    .query(String.class)
                    .single();
            return work.get();
        });
    }

    public void run(UUID company, Runnable work) {
        call(company, () -> {
            work.run();
            return company;
        });
    }
}
