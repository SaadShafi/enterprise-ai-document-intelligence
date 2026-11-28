package com.saadshafi.enterpriseai.docai.application;

import static org.assertj.core.api.Assertions.assertThat;

import com.saadshafi.enterpriseai.docai.domain.model.Prediction;
import com.saadshafi.enterpriseai.docai.domain.model.RiskLevel;
import com.saadshafi.enterpriseai.docai.domain.model.DocumentRequest;
import com.saadshafi.enterpriseai.docai.domain.model.DocumentResult;
import com.saadshafi.enterpriseai.docai.domain.policy.RiskPolicy;
import java.util.ArrayList;
import java.util.List;
import java.util.Map;
import org.junit.jupiter.api.Test;

class DocumentServiceTest {

    private final List<DocumentResult> audited = new ArrayList<>();

    private DocumentService serviceReturning(double score) {
        return new DocumentService(
                request -> new Prediction(score, List.of("feature_a"), "test-1"),
                (request, result) -> audited.add(result),
                new RiskPolicy(0.5, 0.8));
    }

    @Test
    void classifiesHighScoresAsHighRiskAndAuditsTheDecision() {
        DocumentResult result = serviceReturning(0.93).analyze(new DocumentRequest("abc-123", Map.of("amount", 950.0)));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.HIGH);
        assertThat(result.modelVersion()).isEqualTo("test-1");
        assertThat(audited).containsExactly(result);
    }

    @Test
    void classifiesLowScoresAsLowRisk() {
        DocumentResult result = serviceReturning(0.1).analyze(new DocumentRequest("abc-123", Map.of()));

        assertThat(result.riskLevel()).isEqualTo(RiskLevel.LOW);
    }
}
