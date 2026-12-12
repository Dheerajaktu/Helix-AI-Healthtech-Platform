package com.healthcare.helix.hospitalModule.service.imlp;

import java.util.List;

import org.springframework.stereotype.Service;
import org.springframework.transaction.annotation.Transactional;

import com.healthcare.helix.hospitalModule.entity.HospitalsEntity;
import com.healthcare.helix.hospitalModule.repository.HospitalsRepository;
import com.healthcare.helix.hospitalModule.service.HospitalsService;

import lombok.RequiredArgsConstructor;

@Service
@RequiredArgsConstructor
@Transactional
public class HospitalsServiceImpl implements HospitalsService {

    private final HospitalsRepository hospitalsRepository;

    @Override
    @Transactional
    public List<HospitalsEntity> getAllHospitalsByCity(String city) {

        if (city == null || city.isBlank()) {
            throw new IllegalArgumentException("City name cannot be empty");
        }

        return hospitalsRepository.findByCityIgnoreCase(city.trim());
    }

    @Override
    public List<HospitalsEntity> searchHospitalsByCity(String city) {

        if (city == null || city.isBlank()) {
            throw new IllegalArgumentException("City name cannot be empty");
        }

        return hospitalsRepository.findByCityContainingIgnoreCase(city.trim());
    }

}
