package com.healthcare.helix.hospitalModule.dto;

import lombok.*;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor
@Builder
public class DepartmentRequest {
    private String departmentName;

    private Integer hospitalId;
}
