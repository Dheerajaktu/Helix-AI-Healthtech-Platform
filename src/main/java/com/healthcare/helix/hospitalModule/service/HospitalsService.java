package com.healthcare.helix.hospitalModule.service;

import java.util.List;

import com.healthcare.helix.hospitalModule.entity.HospitalsEntity;

public interface HospitalsService {

        List<HospitalsEntity> getAllHospitalsByCity(String city);

        List<HospitalsEntity> searchHospitalsByCity(String city);

        


}
