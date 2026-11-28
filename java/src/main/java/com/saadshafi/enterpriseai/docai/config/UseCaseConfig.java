package com.saadshafi.enterpriseai.docai.config;

import com.saadshafi.enterpriseai.docai.application.DocumentService;
import com.saadshafi.enterpriseai.docai.domain.policy.RiskPolicy;
import com.saadshafi.enterpriseai.docai.domain.port.in.AnalyzeDocumentUseCase;
import com.saadshafi.enterpriseai.docai.domain.port.out.AuditPort;
import com.saadshafi.enterpriseai.docai.domain.port.out.ModelInferencePort;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;

/** Composition root: wires framework-free use cases to their adapters. */
@Configuration
public class UseCaseConfig {

    @Bean
    RiskPolicy riskPolicy(
            @Value("${risk.medium-threshold:0.5}") double medium,
            @Value("${risk.high-threshold:0.8}") double high) {
        return new RiskPolicy(medium, high);
    }

    @Bean
    AnalyzeDocumentUseCase analyzeDocumentUseCase(ModelInferencePort inference, AuditPort audit, RiskPolicy policy) {
        return new DocumentService(inference, audit, policy);
    }
}
