package com.healthcare.helix.config;

import org.apache.kafka.clients.admin.NewTopic;
import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.kafka.config.TopicBuilder;

@Configuration
public class KafkaConfig {

    @Bean
    public NewTopic emailSignUpNotificationTopic() {
        return TopicBuilder
                .name("signup-email-notification")
                .partitions(2)
                .replicas(1)
                .build();
    }

}

