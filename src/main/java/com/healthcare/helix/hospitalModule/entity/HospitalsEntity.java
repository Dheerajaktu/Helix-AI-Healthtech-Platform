
package com.healthcare.helix.hospitalModule.entity;

import java.util.ArrayList;
import java.util.List;

import jakarta.persistence.*;
import lombok.*;

@Entity
@Table(name = "hospital_staging")
@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
@ToString
@EqualsAndHashCode(onlyExplicitlyIncluded = true)
public class HospitalsEntity {

    @Id
    @Column(name = "hospital_id")
    private Integer hospitalId;

    @Column(name = "hospital_name", nullable = false, length = 500)
    private String hospitalName;

    @Column(name = "address", nullable = false, columnDefinition = "TEXT")
    private String address;

    @Column(name = "city", nullable = false, length = 150)
    private String city;

    @Column(name = "pin_code", length = 20)
    private String pinCode;

    @Column(name = "state", nullable = false, length = 100)
    private String state;

    @Column(name = "contact_no", length = 100)
    private String contactNo;

    @Column(name = "status", length = 50)
    private String status;

    @Column(name = "source_page", nullable = false)
    private Integer sourcePage;

    @OneToMany(mappedBy = "hospital", cascade = CascadeType.ALL)
    private List<DepartmentEntity> departments = new ArrayList<>();

    @OneToMany(mappedBy = "hospital", cascade = CascadeType.ALL)
    private List<DoctorEntity> doctors = new ArrayList<>();
}
