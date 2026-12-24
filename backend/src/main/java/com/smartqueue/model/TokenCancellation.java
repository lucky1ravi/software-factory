package com.smartqueue.model;
import jakarta.persistence.*;
import lombok.*;
import org.hibernate.annotations.JdbcTypeCode;
import org.hibernate.annotations.OnDelete;
import org.hibernate.annotations.OnDeleteAction;
import org.hibernate.type.SqlTypes;
import java.time.Instant;

/** A token that its own customer cancelled. QueueToken has no link back, so a note can't travel with token data. */
@Entity @Table(name = "token_cancellation", indexes = {@Index(columnList = "cancelled_at")})
@Getter @Setter @NoArgsConstructor
public class TokenCancellation {
    public enum Reason { WAITED_TOO_LONG, PLANS_CHANGED, BOOKED_BY_MISTAKE, OTHER }

    @Id private Long tokenId;
    /** The database deletes this row together with its token. */
    @OneToOne(optional = false) @MapsId @JoinColumn(name = "token_id") @OnDelete(action = OnDeleteAction.CASCADE)
    private QueueToken token;
    @Column(nullable = false) private Instant cancelledAt = Instant.now();
    /** Null means "No reason given". */
    @Enumerated(EnumType.STRING) @JdbcTypeCode(SqlTypes.VARCHAR) @Column(length = 20) private Reason reason;
    // The limit is 200 characters, but H2 counts an emoji as two.
    @Column(length = 400) private String note;
}
