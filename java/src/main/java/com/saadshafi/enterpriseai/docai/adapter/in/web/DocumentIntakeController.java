package com.saadshafi.enterpriseai.docai.adapter.in.web;

import com.saadshafi.enterpriseai.docai.domain.intake.DocumentCase;
import com.saadshafi.enterpriseai.docai.domain.intake.DocumentCaseRepository;
import jakarta.validation.Valid;
import jakarta.validation.constraints.NotBlank;
import jakarta.validation.constraints.Pattern;
import jakarta.validation.constraints.Size;
import java.time.Clock;
import java.util.List;
import java.util.UUID;
import org.springframework.http.HttpStatus;
import org.springframework.security.core.annotation.AuthenticationPrincipal;
import org.springframework.security.oauth2.jwt.Jwt;
import org.springframework.web.bind.annotation.ExceptionHandler;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.ResponseStatus;
import org.springframework.web.bind.annotation.RestController;
import org.springframework.web.server.ResponseStatusException;

/** Intake workflow API. The acting user always comes from the JWT, never from the request body. */
@RestController
@RequestMapping("/api/v1/documents")
public class DocumentIntakeController {

    private final DocumentCaseRepository repository;
    private final Clock clock = Clock.systemUTC();

    public DocumentIntakeController(DocumentCaseRepository repository) {
        this.repository = repository;
    }

    @PostMapping
    @ResponseStatus(HttpStatus.CREATED)
    public CaseView create(@AuthenticationPrincipal Jwt jwt, @Valid @RequestBody CreateRequest body) {
        DocumentCase documentCase = new DocumentCase(UUID.randomUUID().toString(), body.documentType(),
                jwt.getSubject(), clock);
        repository.save(documentCase);
        return CaseView.of(documentCase);
    }

    @PostMapping("/{id}/extraction")
    public CaseView extraction(@AuthenticationPrincipal Jwt jwt, @PathVariable String id,
            @RequestBody ExtractionRequest body) {
        DocumentCase documentCase = find(id);
        documentCase.recordExtraction(body.needsReview(), jwt.getSubject());
        return CaseView.of(documentCase);
    }

    @PostMapping("/{id}/review")
    public CaseView review(@AuthenticationPrincipal Jwt jwt, @PathVariable String id,
            @Valid @RequestBody ReviewRequest body) {
        DocumentCase documentCase = find(id);
        documentCase.review(jwt.getSubject(), body.approve(), body.note());
        return CaseView.of(documentCase);
    }

    @GetMapping("/{id}")
    public CaseView get(@PathVariable String id) {
        return CaseView.of(find(id));
    }

    private DocumentCase find(String id) {
        return repository.findById(id)
                .orElseThrow(() -> new ResponseStatusException(HttpStatus.NOT_FOUND, "case not found"));
    }

    @ExceptionHandler(IllegalStateException.class)
    @ResponseStatus(HttpStatus.CONFLICT)
    public String conflict(IllegalStateException ex) {
        return ex.getMessage();
    }

    public record CreateRequest(@NotBlank @Pattern(regexp = "cheque|cnic|invoice") String documentType) {
    }

    public record ExtractionRequest(boolean needsReview) {
    }

    public record ReviewRequest(boolean approve, @Size(max = 500) String note) {
    }

    public record CaseView(String id, String documentType, String status, List<DocumentCase.Event> history) {
        static CaseView of(DocumentCase c) {
            return new CaseView(c.id(), c.documentType(), c.status().name(), c.history());
        }
    }
}
