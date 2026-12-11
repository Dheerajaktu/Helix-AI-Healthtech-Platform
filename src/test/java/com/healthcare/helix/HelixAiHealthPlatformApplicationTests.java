package com.healthcare.helix;

import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

import com.healthcare.helix.reportModule.service.CloudStorageService;

@SpringBootTest
class HelixAiHealthPlatformApplicationTests {

	@MockitoBean
	private CloudStorageService cloudStorageService;


	@Test
	void contextLoads() {
	}

}
