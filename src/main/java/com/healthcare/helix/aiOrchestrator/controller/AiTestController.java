package com.healthcare.helix.aiOrchestrator.controller;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;

import com.healthcare.helix.aiOrchestrator.orchestrator.AiOrchestrator;

import org.springframework.web.bind.annotation.RequestBody;

@RestController
@RequestMapping("/api/v1/ai")
public class AiTestController {

    private final AiOrchestrator aiOrchestrator;

    public AiTestController(AiOrchestrator aiOrchestrator) {
        this.aiOrchestrator = aiOrchestrator;
    }

    @PostMapping("/gemini")
    public ResponseEntity<?> testGemini(@RequestBody GenerateRequest request) {
        System.out.println("===PROMPT===:: "+ request);
        if (request.prompt() == null || request.prompt().isBlank()) {
            return ResponseEntity.badRequest().body("Prompt cannot be empty");
        }

        String response = aiOrchestrator.generate(request.prompt());
        return ResponseEntity.ok(new GenerateResponse("gemini", response));
    }

    public record GenerateRequest(String prompt) {}
    public record GenerateResponse(String provider, String response) {}
}

