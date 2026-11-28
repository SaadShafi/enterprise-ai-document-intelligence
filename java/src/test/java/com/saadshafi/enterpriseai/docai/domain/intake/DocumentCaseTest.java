package com.saadshafi.enterpriseai.docai.domain.intake;

import static org.assertj.core.api.Assertions.assertThat;
import static org.assertj.core.api.Assertions.assertThatThrownBy;

import java.time.Clock;
import java.time.Instant;
import java.time.ZoneOffset;
import org.junit.jupiter.api.Test;

class DocumentCaseTest {

    private final Clock clock = Clock.fixed(Instant.parse("2026-01-15T10:00:00Z"), ZoneOffset.UTC);

    @Test
    void lowConfidenceExtractionGoesToReviewThenApproval() {
        var c = new DocumentCase("d1", "cheque", "maker", clock);
        c.recordExtraction(true, "system");
        assertThat(c.status()).isEqualTo(DocumentCase.Status.NEEDS_REVIEW);
        c.review("checker", true, "verified against original");
        assertThat(c.status()).isEqualTo(DocumentCase.Status.APPROVED);
        assertThat(c.history()).hasSize(3);
    }

    @Test
    void uploaderCannotApproveOwnDocument() {
        var c = new DocumentCase("d2", "cnic", "maker", clock);
        c.recordExtraction(false, "system");
        assertThatThrownBy(() -> c.review("maker", true, "self"))
                .isInstanceOf(IllegalStateException.class).hasMessageContaining("maker-checker");
    }

    @Test
    void finalStatesCannotChange() {
        var c = new DocumentCase("d3", "invoice", "maker", clock);
        c.recordExtraction(false, "system");
        c.review("checker", false, "duplicate");
        assertThatThrownBy(() -> c.review("checker2", true, "retry")).isInstanceOf(IllegalStateException.class);
    }
}
