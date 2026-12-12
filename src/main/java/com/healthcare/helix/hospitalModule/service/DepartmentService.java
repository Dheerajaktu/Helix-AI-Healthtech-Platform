package com.healthcare.helix.hospitalModule.service;

import java.util.List;

import com.healthcare.helix.hospitalModule.dto.DepartmentRequest;
import com.healthcare.helix.hospitalModule.dto.DepartmentResponse;

public interface DepartmentService {

    DepartmentResponse createDepartment(DepartmentRequest request);

    List<DepartmentResponse> getAllDepartments();

    DepartmentResponse getDepartmentById(Long departmentId);

    List<DepartmentResponse> getDepartmentsByHospital(Integer hospitalId);

    DepartmentResponse updateDepartment(Long departmentId, DepartmentRequest request);

    void deleteDepartment(Long departmentId);
}