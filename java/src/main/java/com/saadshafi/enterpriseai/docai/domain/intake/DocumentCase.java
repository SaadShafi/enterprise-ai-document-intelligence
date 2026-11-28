package com.saadshafi.enterpriseai.docai.domain.intake;

import java.time.Clock;
import java.time.Instant;
import java.util.ArrayList;
import java.util.EnumSet;
import java.util.List;
import java.util.Map;
import java.util.Objects;
import java.util.Set;

/**
 * Document intake case: a state machine with an audit history and maker-checker approval.
 * RECEIVED -> EXTRACTED | NEEDS_REVIEW -> APPROVED | REJECTED.
 */
public final class DocumentCase {

    public enum Status { RECEIVED, EXTRACTED, NEEDS_REVIEW, APPROVED, REJECTED }

    public record Event(Instant at, String actor, Status from, Status to, String note) {
    }

    private static final Map<Status, Set<Status>> ALLOWED = Map.of(
            Status.RECEIVED, EnumSet.of(Status.EXTRACTED, Status.NEEDS_REVIEW, Status.REJECTED),
            Status.EXTRACTED, EnumSet.of(Status.APPROVED, Status.REJECTED, Status.NEEDS_REVIEW),
            Status.NEEDS_REVIEW, EnumSet.of(Status.APPROVED, Status.REJECTED),
            Status.APPROVED, EnumSet.noneOf(Status.class),
            Status.REJECTED, EnumSet.noneOf(Status.class));

    private final String id;
    private final String documentType;
    private final String uploadedBy;
    private final Clock clock;
    private final List<Event> history = new ArrayList<>();
    private Status status = Status.RECEIVED;

    public DocumentCase(String id, String documentType, String uploadedBy, Clock clock) {
        this.id = requireText(id, "id");
        this.documentType = requireText(documentType, "documentType");
        this.uploadedBy = requireText(uploadedBy, "uploadedBy");
        this.clock = Objects.requireNonNull(clock);
        history.add(new Event(clock.instant(), uploadedBy, null, Status.RECEIVED, "uploaded"));
    }

    private static String requireText(String value, String name) {
        if (value == null || value.isBlank()) {
            throw new IllegalArgumentException(name + " is required");
        }
        return value;
    }

    /** Records the extraction outcome; any field needing review routes the case to a human. */
    public void recordExtraction(boolean anyFieldNeedsReview, String actor) {
        transition(anyFieldNeedsReview ? Status.NEEDS_REVIEW : Status.EXTRACTED, actor,
                anyFieldNeedsReview ? "low-confidence or invalid fields" : "all fields valid");
    }

    /** Maker-checker: the person who uploaded a document can never approve it. */
    public void review(String reviewer, boolean approve, String note) {
        if (uploadedBy.equals(reviewer)) {
            throw new IllegalStateException("maker-checker violation: uploader cannot review own document");
        }
        transition(approve ? Status.APPROVED : Status.REJECTED, reviewer, note);
    }

    private void transition(Status to, String actor, String note) {
        if (!ALLOWED.get(status).contains(to)) {
            throw new IllegalStateException("illegal transition " + status + " -> " + to);
        }
        history.add(new Event(clock.instant(), actor, status, to, note));
        status = to;
    }

    public String id() {
        return id;
    }

    public String documentType() {
        return documentType;
    }

    public Status status() {
        return status;
    }

    public List<Event> history() {
        return List.copyOf(history);
    }
}
