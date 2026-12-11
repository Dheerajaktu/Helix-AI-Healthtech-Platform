package com.healthcare.helix.notification.dto;

import java.time.Instant;
import java.util.UUID;

public record RegistrationEmailEvent(
        String eventId,
        String userId,
        String email,
        String firstName,
        String lastName,
        Instant createdAt) {

    public static RegistrationEmailEvent create(UUID userId, String email, String firstName, String lastName) {
        return new RegistrationEmailEvent(
                UUID.randomUUID().toString(),
                userId.toString(),
                email,
                firstName,
                lastName,
                Instant.now());
    }
}
