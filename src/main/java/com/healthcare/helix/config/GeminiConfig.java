package com.healthcare.helix.config;

import org.springframework.context.annotation.Bean;
import org.springframework.context.annotation.Configuration;
import org.springframework.beans.factory.annotation.Value;

import com.google.genai.Client;

@Configuration
public class GeminiConfig {

    @Bean
    public Client geminiClient(@Value("${GEMINI_API_KEY}") String apiKey) {

        return Client.builder().apiKey(apiKey).build();
    }

}
