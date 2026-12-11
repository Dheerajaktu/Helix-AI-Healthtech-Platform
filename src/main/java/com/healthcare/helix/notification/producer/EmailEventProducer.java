package com.healthcare.helix.notification.producer;

import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Component;
import org.springframework.transaction.event.TransactionPhase;
import org.springframework.transaction.event.TransactionalEventListener;

import com.healthcare.helix.notification.dto.RegistrationEmailEvent;

import lombok.RequiredArgsConstructor;
import lombok.extern.slf4j.Slf4j;

@Component
@RequiredArgsConstructor
@Slf4j
public class EmailEventProducer {

    private static final String TOPIC = "signup-email-notification";
    private final KafkaTemplate<String, RegistrationEmailEvent> kafkaTemplate;

    @TransactionalEventListener(phase = TransactionPhase.AFTER_COMMIT)
    public void publishRegistrationEmail(RegistrationEmailEvent event) {
        kafkaTemplate.send(
                TOPIC,
                event.userId(),
                event).whenComplete((result, exception) -> {/* Internally This uses ComplatableFuture */
                    if (exception != null) {
                        log.error(
                                "Failed to publish registration email event for userId: {}",
                                event.userId(),
                                exception);
                    } else {
                        log.info(
                                "Registration email event published successfully. Topic: {}, Partition: {}",
                                result.getRecordMetadata().topic(),
                                result.getRecordMetadata().partition());
                    }
                });
    }
}
