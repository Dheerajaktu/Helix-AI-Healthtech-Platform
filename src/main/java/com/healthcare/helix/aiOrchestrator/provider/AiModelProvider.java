package com.healthcare.helix.aiOrchestrator.provider;

public interface AiModelProvider {

    String getProviderName();

    String generate(String prompt);


}
