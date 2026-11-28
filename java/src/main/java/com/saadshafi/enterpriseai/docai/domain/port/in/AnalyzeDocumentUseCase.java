package com.saadshafi.enterpriseai.docai.domain.port.in;

import com.saadshafi.enterpriseai.docai.domain.model.DocumentRequest;
import com.saadshafi.enterpriseai.docai.domain.model.DocumentResult;

/** Inbound port (driving side): what the outside world can ask this service to do. */
public interface AnalyzeDocumentUseCase {

    DocumentResult analyze(DocumentRequest request);
}
