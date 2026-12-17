package com.healthcare.helix.aiOrchestrator.orchestrator;

import java.util.List;

import org.springframework.beans.factory.annotation.Value;
import org.springframework.stereotype.Service;

import com.healthcare.helix.aiOrchestrator.provider.AiModelProvider;

@Service
public class AiOrchestrator {

    private List<AiModelProvider> providers;
    private final String activeProvider;

    public AiOrchestrator(List<AiModelProvider> providers, @Value("${helix.ai.provider}") String activeProvider) {
        this.providers = providers;
        this.activeProvider = activeProvider;
    }

    public String generate(String prompt) {

        AiModelProvider provider = providers.stream()
                .filter(p -> p.getProviderName()
                        .equalsIgnoreCase(activeProvider))
                .findFirst()
                .orElseThrow(() -> new IllegalStateException(
                        "AI provider not found: " + activeProvider));
        return provider.generate(prompt);
    }

}
