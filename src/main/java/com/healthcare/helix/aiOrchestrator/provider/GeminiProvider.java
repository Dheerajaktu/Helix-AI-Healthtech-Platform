package com.healthcare.helix.aiOrchestrator.provider;

import org.springframework.stereotype.Component;
import org.springframework.beans.factory.annotation.Value;
import com.google.genai.Client;
import com.google.genai.types.GenerateContentConfig;
import com.google.genai.types.GenerateContentResponse;

@Component
public class GeminiProvider implements AiModelProvider {

    private final Client geminiClient;
    private final String modelName;

    public GeminiProvider(
            Client geminiClient,
            @Value("${helix.ai.models.gemini.name}") String modelName) {

        this.geminiClient = geminiClient;
        this.modelName = modelName;
    }

    public String getProviderName() {
        return "gemini";
    }

    @Override
    public String generate(String prompt) {

        System.out.println("Gemini Model: [" + modelName + "]");

        // GenerateContentResponse response =
        //         geminiClient.models.generateContent(
        //                 modelName,
        //                 prompt,
        //                 null
        //         );

        // return response.text();



         GenerateContentConfig config = GenerateContentConfig.builder()
            .responseMimeType("application/json")
            .build();

    GenerateContentResponse response =
            geminiClient.models.generateContent(
                    modelName,
                    prompt,
                    config
            );

    return response.text();
    }
}
