package com.healthcare.helix.hospitalModule.repository;

import java.util.List;

import org.springframework.data.jpa.repository.JpaRepository;

import com.healthcare.helix.hospitalModule.entity.DepartmentEntity;

public interface DepartmentRepository extends JpaRepository<DepartmentEntity, Long>{

    List<DepartmentEntity> findByHospital_HospitalId(Integer hospitalId);

    boolean existsByDepartmentNameIgnoreCaseAndHospital_HospitalId(
        String departmentName,
        Integer hospitalId
);

boolean existsByDepartmentNameIgnoreCaseAndHospital_HospitalIdAndDepartmentIdNot(
        String departmentName,
        Integer hospitalId,
        Long departmentId
);

}
