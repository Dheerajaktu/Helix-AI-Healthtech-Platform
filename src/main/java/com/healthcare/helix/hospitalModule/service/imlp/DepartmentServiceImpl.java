package com.healthcare.helix.hospitalModule.service.imlp;

import java.util.List;
import org.springframework.stereotype.Service;
import com.healthcare.helix.hospitalModule.dto.DepartmentRequest;
import com.healthcare.helix.hospitalModule.dto.DepartmentResponse;
import com.healthcare.helix.hospitalModule.entity.DepartmentEntity;
import com.healthcare.helix.hospitalModule.entity.HospitalsEntity;
import com.healthcare.helix.hospitalModule.repository.DepartmentRepository;
import com.healthcare.helix.hospitalModule.repository.HospitalsRepository;
import com.healthcare.helix.hospitalModule.service.DepartmentService;
import org.springframework.transaction.annotation.Transactional;
import lombok.RequiredArgsConstructor;

@Service
@RequiredArgsConstructor
public class DepartmentServiceImpl implements DepartmentService {

    private final DepartmentRepository departmentRepository;
    private final HospitalsRepository hospitalsRepository;

    public DepartmentResponse createDepartment(DepartmentRequest request) {

        validateRequest(request);

        HospitalsEntity hospital = getHospital(request.getHospitalId());

        if (departmentRepository
                .existsByDepartmentNameIgnoreCaseAndHospital_HospitalId(
                        request.getDepartmentName().trim(),
                        request.getHospitalId())) {
            throw new IllegalArgumentException(
                    "Department already exists in this hospital");
        }

        DepartmentEntity department = DepartmentEntity.builder()
                .departmentName(request.getDepartmentName().trim())
                .hospital(hospital)
                .build();

        DepartmentEntity saved = departmentRepository.save(department);

        return mapToResponse(saved);
    }

//     @Transactional(readOnly = true, transactionManager = "mysqlTransactionManager")
    @Transactional
    public List<DepartmentResponse> getAllDepartments() {

        return departmentRepository.findAll()
                .stream()
                .map(this::mapToResponse)
                .toList();
    }

//     @Transactional(readOnly = true, transactionManager = "mysqlTransactionManager")
    @Transactional
    public DepartmentResponse getDepartmentById(Long departmentId) {

        DepartmentEntity department = departmentRepository
                .findById(departmentId)
                .orElseThrow(() -> new IllegalArgumentException(
                        "Department not found: " + departmentId));

        return mapToResponse(department);
    }

//     @Transactional(readOnly = true, transactionManager = "mysqlTransactionManager")
   @Transactional
    public List<DepartmentResponse> getDepartmentsByHospital(
            Integer hospitalId) {

        getHospital(hospitalId);

        return departmentRepository
                .findByHospital_HospitalId(hospitalId)
                .stream()
                .map(this::mapToResponse)
                .toList();
    }

    public DepartmentResponse updateDepartment(Long departmentId, DepartmentRequest request) {

        validateRequest(request);
        DepartmentEntity department = departmentRepository
                .findById(departmentId)
                .orElseThrow(() -> new IllegalArgumentException(
                        "Department not found: " + departmentId));

        HospitalsEntity hospital = getHospital(request.getHospitalId());

        // boolean duplicate = departmentRepository
        // .existsByDepartmentNameIgnoreCaseAndHospitalId(
        // request.getDepartmentName().trim(),
        // request.getHospitalId());

        boolean duplicate = departmentRepository
                .existsByDepartmentNameIgnoreCaseAndHospital_HospitalIdAndDepartmentIdNot(
                        request.getDepartmentName().trim(),
                        request.getHospitalId(),
                        departmentId);

        if (duplicate && !department.getHospital().getHospitalId()
                .equals(request.getHospitalId())) {
            throw new IllegalArgumentException(
                    "Department already exists in this hospital");
        }

        department.setDepartmentName(request.getDepartmentName().trim());
        department.setHospital(hospital);

        return mapToResponse(departmentRepository.save(department));
    }

    public void deleteDepartment(Long departmentId) {

        DepartmentEntity department = departmentRepository
                .findById(departmentId)
                .orElseThrow(() -> new IllegalArgumentException(
                        "Department not found: " + departmentId));

        departmentRepository.delete(department);
    }

    private HospitalsEntity getHospital(Integer hospitalId) {

        return hospitalsRepository.findById(hospitalId)
                .orElseThrow(() -> new IllegalArgumentException(
                        "Hospital not found: " + hospitalId));
    }

    private void validateRequest(DepartmentRequest request) {

        if (request == null
                || request.getDepartmentName() == null
                || request.getDepartmentName().isBlank()
                || request.getHospitalId() == null) {

            throw new IllegalArgumentException(
                    "Department name and hospital ID are required");
        }
    }

    private DepartmentResponse mapToResponse(
            DepartmentEntity department) {

        return DepartmentResponse.builder()
                .departmentId(department.getDepartmentId())
                .departmentName(department.getDepartmentName())
                .hospitalId(department.getHospital().getHospitalId())
                .hospitalName(department.getHospital().getHospitalName())
                .build();
    }

}
