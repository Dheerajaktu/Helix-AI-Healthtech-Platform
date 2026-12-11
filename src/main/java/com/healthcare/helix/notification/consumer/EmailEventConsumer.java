package com.healthcare.helix.notification.consumer;

import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Component;

import com.healthcare.helix.notification.dto.RegistrationEmailEvent;
import com.healthcare.helix.notification.emailService.EmailService;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;

@Component
@RequiredArgsConstructor
@Slf4j
public class EmailEventConsumer {

    private final EmailService email;

    @KafkaListener(topics = "signup-email-notification", groupId = "signup-email-consumer-group")
    public void consumeRegistrationEmail(RegistrationEmailEvent event) {
        log.info("Received registration email event for: {}", event.email());
        String fullName = (event.firstName() + " " + (event.lastName() == null ? "" : event.lastName())).trim();

        String subject = "Welcome to Helix AI Health Platform";

        String body = """
                Hello %s,

                Welcome to Helix AI Health Platform!

                Your account has been successfully registered.

                We are glad to have you with us.

                Regards,
                Helix AI Health Platform Team
                """.formatted(fullName);
        email.sendEmail(event.email(), subject, body);
        log.info("Registration email sent successfully to: {}", event.email());
    }
}
