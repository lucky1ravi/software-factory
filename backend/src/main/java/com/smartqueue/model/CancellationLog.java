package com.smartqueue.model;
import jakarta.persistence.*;
import lombok.*;
import java.time.Instant;

/** Who saved a reason or note, never its text. Plain ids without foreign keys, so a row outlives its token. */
@Entity @Getter @Setter @NoArgsConstructor
public class CancellationLog {
    @Id @GeneratedValue(strategy = GenerationType.IDENTITY) private Long id;
    @Column(nullable = false) private Long accountId;
    @Column(nullable = false, unique = true) private Long tokenId;
    @Column(nullable = false) private Instant savedAt = Instant.now();
}
