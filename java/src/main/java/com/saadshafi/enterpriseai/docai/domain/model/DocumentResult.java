package com.saadshafi.enterpriseai.docai.domain.model;

import java.util.List;

/** Outcome returned to callers and written to the audit trail. */
public record DocumentResult(
        String subjectId,
        double score,
        RiskLevel riskLevel,
        List<String> reasons,
        String modelVersion) {

    public DocumentResult {
        reasons = reasons == null ? List.of() : List.copyOf(reasons);
    }
}
