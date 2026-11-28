package com.saadshafi.enterpriseai.docai.application;

import com.saadshafi.enterpriseai.docai.domain.model.Prediction;
import com.saadshafi.enterpriseai.docai.domain.model.DocumentRequest;
import com.saadshafi.enterpriseai.docai.domain.model.DocumentResult;
import com.saadshafi.enterpriseai.docai.domain.policy.RiskPolicy;
import com.saadshafi.enterpriseai.docai.domain.port.in.AnalyzeDocumentUseCase;
import com.saadshafi.enterpriseai.docai.domain.port.out.AuditPort;
import com.saadshafi.enterpriseai.docai.domain.port.out.ModelInferencePort;
import java.util.Objects;

/**
 * Application service (use case). Framework-free: it only knows ports, which keeps it
 * testable without Spring and lets adapters be swapped (Adapter + Strategy patterns).
 */
public final class DocumentService implements AnalyzeDocumentUseCase {

    private final ModelInferencePort inference;
    private final AuditPort audit;
    private final RiskPolicy policy;

    public DocumentService(ModelInferencePort inference, AuditPort audit, RiskPolicy policy) {
        this.inference = Objects.requireNonNull(inference);
        this.audit = Objects.requireNonNull(audit);
        this.policy = Objects.requireNonNull(policy);
    }

    @Override
    public DocumentResult analyze(DocumentRequest request) {
        Prediction prediction = inference.predict(request);
        DocumentResult result = new DocumentResult(
                request.subjectId(),
                prediction.score(),
                policy.classify(prediction.score()),
                prediction.reasons(),
                prediction.modelVersion());
        audit.record(request, result);
        return result;
    }
}
