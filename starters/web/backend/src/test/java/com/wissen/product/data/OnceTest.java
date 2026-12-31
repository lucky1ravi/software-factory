package com.wissen.product.data;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import com.wissen.product.auth.SignedInUser;
import com.wissen.product.support.ApiTest;
import java.util.UUID;
import java.util.concurrent.CompletableFuture;
import java.util.concurrent.CountDownLatch;
import java.util.concurrent.TimeUnit;
import java.util.concurrent.atomic.AtomicInteger;
import org.junit.jupiter.api.Test;
import org.springframework.beans.factory.annotation.Autowired;

class OnceTest extends ApiTest {

    record Order(String what) {
    }

    record Number(int number) {
    }

    @Autowired
    private Once once;

    @Test
    void aKeyCountsForOneThingOnly() {
        SignedInUser admin = company("Once");
        String key = UUID.randomUUID().toString();
        once.call(admin, key, new Order("a"), Number.class, () -> new Number(1));
        assertThat(once.call(admin, key, new Order("a"), Number.class, () -> new Number(2)))
                .isEqualTo(new Number(1));
        assertThatThrownBy(() -> once.call(admin, key, new Order("b"), Number.class, () -> new Number(3)))
                .hasMessageContaining("already sent");
        assertThatThrownBy(() -> once.call(admin, "short", new Order("a"), Number.class, () -> new Number(4)))
                .hasMessageContaining("can't be used");
    }

    @Test
    void twoCallsAtTheSameMomentDoItOnce() throws Exception {
        SignedInUser admin = company("Together");
        String key = UUID.randomUUID().toString();
        AtomicInteger times = new AtomicInteger();
        CountDownLatch started = new CountDownLatch(1);
        CountDownLatch goOn = new CountDownLatch(1);
        CompletableFuture<Number> first = CompletableFuture.supplyAsync(() ->
                once.call(admin, key, new Order("a"), Number.class, () -> {
                    started.countDown();
                    await(goOn);
                    return new Number(times.incrementAndGet());
                }));
        await(started);
        CompletableFuture<Number> second = CompletableFuture.supplyAsync(() ->
                once.call(admin, key, new Order("a"), Number.class, () -> new Number(times.incrementAndGet())));
        Thread.sleep(300);
        assertThat(second).isNotDone();
        goOn.countDown();
        assertThat(first.get(10, TimeUnit.SECONDS)).isEqualTo(new Number(1));
        assertThat(second.get(10, TimeUnit.SECONDS)).isEqualTo(new Number(1));
        assertThat(times).hasValue(1);
    }

    @Test
    void whatFailedCanBeTriedAgainWithTheSameKey() {
        SignedInUser admin = company("Again");
        String key = UUID.randomUUID().toString();
        assertThatThrownBy(() -> once.call(admin, key, new Order("a"), Number.class, () -> {
            throw new IllegalStateException("broken");
        })).hasMessage("broken");
        assertThat(once.call(admin, key, new Order("a"), Number.class, () -> new Number(7)))
                .isEqualTo(new Number(7));
    }

    @Test
    void aKeyOfSomebodyElseTellsNothing() {
        SignedInUser one = company("One");
        SignedInUser other = company("Other");
        String key = UUID.randomUUID().toString();
        once.call(one, key, new Order("a"), Number.class, () -> new Number(1));
        assertThat(once.call(other, key, new Order("a"), Number.class, () -> new Number(2)))
                .isEqualTo(new Number(2));
    }

    @Test
    void aNoteIsForgottenAfterADay() {
        SignedInUser admin = company("Old");
        String key = UUID.randomUUID().toString();
        scope.run(admin.companyId(), () -> database.sql("""
                        INSERT INTO done_calls (company_id, user_id, call_key, sent, answer, done_at)
                        VALUES (:company, :user, :key, 'x', '{}', now() - interval '25 hours')""")
                .param("company", admin.companyId()).param("user", admin.id()).param("key", key).update());
        assertThat(once.call(admin, key, new Order("a"), Number.class, () -> new Number(3)))
                .isEqualTo(new Number(3));
    }

    @Test
    void withoutAKeyNothingIsRemembered() {
        SignedInUser admin = company("Free");
        AtomicInteger times = new AtomicInteger();
        for (int i = 0; i < 2; i++) {
            once.call(admin, null, new Order("a"), Number.class, () -> new Number(times.incrementAndGet()));
        }
        assertThat(times).hasValue(2);
    }

    private static void await(CountDownLatch latch) {
        try {
            assertThat(latch.await(10, TimeUnit.SECONDS)).isTrue();
        } catch (InterruptedException problem) {
            throw new IllegalStateException(problem);
        }
    }
}
