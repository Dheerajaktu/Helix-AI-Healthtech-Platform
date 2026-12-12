package com.healthcare.helix.hospitalModule.dto;

import lombok.*;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class DepartmentResponse {
    private Long departmentId;

    private String departmentName;

    private Integer hospitalId;

    private String hospitalName;
}
