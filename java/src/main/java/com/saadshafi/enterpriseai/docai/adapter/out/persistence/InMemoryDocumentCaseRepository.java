package com.saadshafi.enterpriseai.docai.adapter.out.persistence;

import com.saadshafi.enterpriseai.docai.domain.intake.DocumentCase;
import com.saadshafi.enterpriseai.docai.domain.intake.DocumentCaseRepository;
import java.util.Map;
import java.util.Optional;
import java.util.concurrent.ConcurrentHashMap;
import org.springframework.stereotype.Repository;

@Repository
public class InMemoryDocumentCaseRepository implements DocumentCaseRepository {

    private final Map<String, DocumentCase> cases = new ConcurrentHashMap<>();

    @Override
    public void save(DocumentCase documentCase) {
        cases.put(documentCase.id(), documentCase);
    }

    @Override
    public Optional<DocumentCase> findById(String id) {
        return Optional.ofNullable(cases.get(id));
    }
}
