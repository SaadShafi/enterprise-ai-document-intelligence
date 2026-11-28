package com.saadshafi.enterpriseai.docai.domain.port.out;

import com.saadshafi.enterpriseai.docai.domain.model.DocumentRequest;
import com.saadshafi.enterpriseai.docai.domain.model.DocumentResult;

/** Outbound port for the audit trail (log, database or event store). */
@FunctionalInterface
public interface AuditPort {

    void record(DocumentRequest request, DocumentResult result);
}
