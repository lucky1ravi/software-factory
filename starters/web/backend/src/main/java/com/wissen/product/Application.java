package com.wissen.product;

import com.wissen.product.config.ProductProperties;
import java.util.TimeZone;
import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.boot.context.properties.EnableConfigurationProperties;

@SpringBootApplication
@EnableConfigurationProperties(ProductProperties.class)
public class Application {

    public static void main(String[] args) {
        // Times are kept in UTC wherever the app runs. The driver also tells the database
        // this zone, and a database can refuse a computer's old name for it.
        TimeZone.setDefault(TimeZone.getTimeZone("UTC"));
        SpringApplication.run(Application.class, args);
    }
}
