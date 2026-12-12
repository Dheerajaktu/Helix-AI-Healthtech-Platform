package com.healthcare.helix.hospitalModule.repository;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;
import org.springframework.stereotype.Repository;

import com.healthcare.helix.hospitalModule.entity.HospitalsEntity;

@Repository
public interface HospitalsRepository extends JpaRepository<HospitalsEntity, Integer>{

    // Exact match, case-insensitive
    List<HospitalsEntity> findByCityIgnoreCase(String city);

    // Partial match, case-insensitive
    List<HospitalsEntity> findByCityContainingIgnoreCase(String city);
    

    
}
