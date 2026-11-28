package com.saadshafi.enterpriseai.docai.domain.port.out;

import com.saadshafi.enterpriseai.docai.domain.model.Prediction;
import com.saadshafi.enterpriseai.docai.domain.model.DocumentRequest;

/** Outbound port (driven side): any model runtime (Python service, ONNX, DJL) can implement it. */
@FunctionalInterface
public interface ModelInferencePort {

    Prediction predict(DocumentRequest request);
}
