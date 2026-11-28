package com.saadshafi.enterpriseai.docai.domain.intake;

import java.util.Optional;

/** Outbound port for persisting cases (in-memory adapter now, PostgreSQL adapter later). */
public interface DocumentCaseRepository {

    void save(DocumentCase documentCase);

    Optional<DocumentCase> findById(String id);
}
