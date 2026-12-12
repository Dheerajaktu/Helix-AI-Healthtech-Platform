package com.healthcare.helix.hospitalModule.controller;

import java.util.List;

import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.GetMapping;
import org.springframework.web.bind.annotation.PathVariable;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RequestParam;
import org.springframework.web.bind.annotation.RestController;

import com.healthcare.helix.hospitalModule.entity.HospitalsEntity;
import com.healthcare.helix.hospitalModule.service.HospitalsService;

import lombok.RequiredArgsConstructor;

@RestController
@RequestMapping("/api/v1/hospitals")
@RequiredArgsConstructor
public class HospitalsController {

    private final HospitalsService hospitalsService;

    @GetMapping("/city/{city}")
    public ResponseEntity<List<HospitalsEntity>> getAllHospitalsByCity(
            @PathVariable String city) {

        return ResponseEntity.ok(
                hospitalsService.getAllHospitalsByCity(city));
    }

    @GetMapping("/search")
    public ResponseEntity<List<HospitalsEntity>> searchHospitalsByCity(
            @RequestParam String city) {

        return ResponseEntity.ok(
                hospitalsService.searchHospitalsByCity(city));
    }

}
